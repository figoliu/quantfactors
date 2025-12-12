import os
import sys

# Add the project root directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

import time
import threading
from quant_factors.data.downloader import download_qlib_data
from quant_factors.utils.logger import logger


class DataUpdater:
    """
    数据更新器，负责调度和执行数据更新任务
    实现了锁定机制，确保数据更新不会影响Jupyter Notebook的正常使用
    """
    
    def __init__(self):
        self._lock = threading.Lock()
        self._is_updating = False
        # 使用跨平台兼容的临时目录
        import tempfile
        self._lock_file = os.path.join(tempfile.gettempdir(), "qlib_data_update.lock")
    
    def _acquire_lock(self):
        """
        获取数据更新锁
        
        Returns:
            bool: 是否成功获取锁
        """
        # 使用文件锁和内存锁双重保护
        if self._lock.acquire(blocking=False):
            if not os.path.exists(self._lock_file):
                try:
                    with open(self._lock_file, 'w') as f:
                        f.write(str(os.getpid()))
                    return True
                except Exception as e:
                    logger.error(f"Failed to create lock file: {e}")
                    self._lock.release()
        return False
    
    def _release_lock(self):
        """
        释放数据更新锁
        """
        try:
            if os.path.exists(self._lock_file):
                os.remove(self._lock_file)
        except Exception as e:
            logger.error(f"Failed to remove lock file: {e}")
        finally:
            self._lock.release()
    
    def update_data(self):
        """
        执行数据更新
        
        Returns:
            bool: 数据更新是否成功
        """
        logger.info("Starting data update process...")
        
        # 尝试获取锁
        if not self._acquire_lock():
            logger.warning("Data update is already in progress, skipping this update")
            return False
        
        self._is_updating = True
        success = False
        
        try:
            # 执行数据下载
            success = download_qlib_data()
            
            if success:
                logger.info("Data update completed successfully")
            else:
                logger.error("Data update failed")
                
        except Exception as e:
            logger.error(f"Unexpected error during data update: {e}")
        finally:
            # 释放锁
            self._release_lock()
            self._is_updating = False
        
        return success
    
    def is_updating(self):
        """
        检查是否正在进行数据更新
        
        Returns:
            bool: 是否正在进行数据更新
        """
        return self._is_updating


# 创建全局数据更新器实例
updater = DataUpdater()


def main():
    """
    主函数，用于直接执行数据更新
    """
    success = updater.update_data()
    exit(0 if success else 1)


if __name__ == "__main__":
    main()