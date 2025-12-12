import os
import sys
import time

# Add the project root directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

import requests
import tarfile
import tempfile
from quant_factors.utils.logger import logger

def download_qlib_data(max_retries=3, retry_delay=5):
    """
    从GitHub仓库下载最新的QLib数据，支持重试机制
    
    Args:
        max_retries: 最大重试次数
        retry_delay: 重试间隔（秒）
    
    Returns:
        bool: 数据下载和更新是否成功
    """
    retries = 0
    while retries <= max_retries:
        try:
            # 获取环境变量
            github_repo = os.environ.get('GITHUB_REPO', 'https://github.com/chenditc/investment_data')
            data_dir = os.environ.get('DATA_DIR', '~/.qlib/qlib_data/cn_data/qlib_bin')
            
            # 解析数据目录
            data_dir = os.path.expanduser(data_dir)
            os.makedirs(data_dir, exist_ok=True)
            
            # 构建下载URL
            download_url = f"{github_repo}/releases/latest/download/qlib_bin.tar.gz"
            logger.info(f"Downloading QLib data from {download_url}... (Attempt {retries+1}/{max_retries+1})")
            
            # 下载文件到临时目录
            with tempfile.NamedTemporaryFile(suffix='.tar.gz', delete=False) as tmp_file:
                # 使用更可靠的请求参数
                response = requests.get(
                    download_url, 
                    stream=True, 
                    timeout=300,
                    headers={
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                    },
                    allow_redirects=True
                )
                response.raise_for_status()
                
                total_size = int(response.headers.get('content-length', 0))
                downloaded_size = 0
                start_time = time.time()
                
                # 格式化文件大小
                def format_size(size_bytes):
                    if size_bytes < 1024:
                        return f"{size_bytes} B"
                    elif size_bytes < 1024 * 1024:
                        return f"{size_bytes / 1024:.2f} KB"
                    elif size_bytes < 1024 * 1024 * 1024:
                        return f"{size_bytes / (1024 * 1024):.2f} MB"
                    else:
                        return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"
                
                total_size_str = format_size(total_size)
                last_log_time = 0
                log_interval = 1  # 日志输出间隔（秒）
                last_progress = -1
                
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        tmp_file.write(chunk)
                        downloaded_size += len(chunk)
                        
                        if total_size > 0:
                            progress = (downloaded_size / total_size) * 100
                            current_time = time.time()
                            
                            # 只有当进度变化超过0.1%或时间间隔超过1秒时才输出日志
                            if (progress - last_progress > 0.1 or current_time - last_log_time > log_interval):
                                elapsed_time = current_time - start_time
                                if elapsed_time > 0:
                                    download_speed = downloaded_size / elapsed_time
                                    speed_str = format_size(download_speed) + "/s"
                                else:
                                    speed_str = "0 B/s"
                                
                                downloaded_str = format_size(downloaded_size)
                                logger.info(f"Download progress: {progress:.2f}% | {downloaded_str} / {total_size_str} | Speed: {speed_str}")
                                
                                last_log_time = current_time
                                last_progress = progress
            
            logger.info(f"Data downloaded successfully to {tmp_file.name}")
            
            # 解压文件到数据目录
            logger.info(f"Extracting data to {data_dir}...")
            with tarfile.open(tmp_file.name, 'r:gz') as tar:
                tar.extractall(path=data_dir)
            
            logger.info(f"Data extracted successfully to {data_dir}")
            
            # 删除临时文件
            os.unlink(tmp_file.name)
            logger.info("Temporary file deleted")
            
            return True
            
        except requests.exceptions.ConnectionError as e:
            logger.error(f"Network connection error: {e}")
            retries += 1
            if retries <= max_retries:
                logger.info(f"Retrying in {retry_delay} seconds...")
                time.sleep(retry_delay)
                continue
            else:
                logger.error(f"Failed to download data after {max_retries+1} attempts")
                return False
        except requests.exceptions.Timeout as e:
            logger.error(f"Request timeout: {e}")
            retries += 1
            if retries <= max_retries:
                logger.info(f"Retrying in {retry_delay} seconds...")
                time.sleep(retry_delay)
                continue
            else:
                logger.error(f"Failed to download data after {max_retries+1} attempts")
                return False
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to download data: {e}")
            retries += 1
            if retries <= max_retries:
                logger.info(f"Retrying in {retry_delay} seconds...")
                time.sleep(retry_delay)
                continue
            else:
                logger.error(f"Failed to download data after {max_retries+1} attempts")
                return False
        except tarfile.TarError as e:
            logger.error(f"Failed to extract data: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error during data update: {e}")
            import traceback
            logger.error(f"Detailed error: {traceback.format_exc()}")
            return False
    return False


if __name__ == "__main__":
    print("Starting download_qlib_data...")
    success = download_qlib_data(max_retries=1, retry_delay=2)
    print(f"Download result: {success}")
    if not success:
        exit(1)