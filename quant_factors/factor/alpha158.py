import os
import sys
import datetime

# Add the project root directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

import pandas as pd
import qlib
from qlib.data import D
from qlib.contrib.data.handler import Alpha158
from qlib.data.dataset import DatasetH
from quant_factors.utils.logger import logger


def calculate_alpha158():
    """
    计算Alpha158因子并保存为Parquet文件
    
    Returns:
        bool: 因子计算是否成功
    """
    try:
        # 获取环境变量
        data_dir = os.environ.get('DATA_DIR', '~/.qlib/qlib_data/cn_data/qlib_bin')
        output_dir = os.environ.get('FACTOR_DIR', '~/.qlib/qlib_data/cn_data/factors')
        
        # 解析目录
        data_dir = os.path.expanduser(data_dir)
        output_dir = os.path.expanduser(output_dir)
        os.makedirs(output_dir, exist_ok=True)
        
        # 打印目录信息
        logger.info(f"Data directory: {data_dir}")
        logger.info(f"Output directory: {output_dir}")
        logger.info(f"Data directory exists: {os.path.exists(data_dir)}")
        
        # 初始化QLib
        logger.info(f"Initializing QLib with data directory: {data_dir}...")
        # 使用QLib 0.9.7版本的正确初始化方式
        qlib.init(
            provider_uri=data_dir,
            region="cn"
        )
        logger.info("QLib initialized successfully")
        
        # 计算日期范围：从2020-01-01到当前日期（19点以前算前一天）
        start_time = '2020-01-01'
        now = datetime.datetime.now()
        
        # 如果当前时间小于19点，使用前一天的日期
        if now.hour < 19:
            end_time = (now - datetime.timedelta(days=1)).strftime('%Y-%m-%d')
        else:
            end_time = now.strftime('%Y-%m-%d')
        
        logger.info(f"Calculating Alpha158 factors from {start_time} to {end_time}...")
        
        # 检查数据目录结构
        logger.info(f"Checking data directory structure...")
        logger.info(f"Data directory contents: {os.listdir(data_dir)}")
        
        # 检查qlib_bin目录是否存在
        qlib_bin_dir = os.path.join(data_dir, "qlib_bin")
        if os.path.exists(qlib_bin_dir):
            logger.info(f"qlib_bin directory exists, contents: {os.listdir(qlib_bin_dir)}")
        else:
            logger.warning(f"qlib_bin directory does not exist at {qlib_bin_dir}")
        
        # 读取日历文件，获取可用的最新日期
        logger.info("Reading calendar file to determine available time range...")
        calendar_file = os.path.join(data_dir, "calendars", "day.txt")
        with open(calendar_file, 'r') as f:
            dates = [line.strip() for line in f if line.strip()]
        
        if not dates:
            logger.error("Calendar file is empty!")
            return False
        
        # 获取最新的可用日期
        latest_available_date = dates[-1]
        logger.info(f"Latest available date in calendar: {latest_available_date}")
        latest_available_datetime = datetime.datetime.strptime(latest_available_date, "%Y-%m-%d")
        
        # 确定结束时间：根据用户要求的规则
        now = datetime.datetime.now()
        if now.hour < 19 or (now.hour == 19 and now.minute < 45):
            # 19点45前取前一天
            requested_end_date = now - datetime.timedelta(days=1)
        else:
            # 19点45到24点取当天
            requested_end_date = now
        
        # 但不能超过日历文件中的最新日期
        end_date = min(requested_end_date, latest_available_datetime)
        end_time = end_date.strftime('%Y-%m-%d')
        
        # 计算起始时间：结束时间前90天
        start_date = end_date - datetime.timedelta(days=90)
        start_time = start_date.strftime('%Y-%m-%d')
        
        logger.info(f"Using time range: {start_time} to {end_time}")
        
        # 使用沪深300成分股作为样本，计算速度更快
        logger.info("Using CSI300 instruments for factor calculation (faster)")
        # 读取沪深300成分股
        instruments_file = os.path.join(data_dir, "instruments", "csi300.txt")
        logger.info(f"Reading CSI300 instruments from: {instruments_file}")
        
        all_instruments = []
        with open(instruments_file, 'r') as f:
            for line in f:
                if line.strip():
                    # 提取股票代码（去除制表符分隔的额外信息）
                    stock_code = line.strip().split('\t')[0]
                    all_instruments.append(stock_code)
        
        logger.info(f"Found {len(all_instruments)} CSI300 instruments")
        logger.info(f"Sample instruments: {all_instruments[:5]}")
        
        # 使用前50只股票进行计算，加快测试速度
        max_instruments = 50
        all_instruments = all_instruments[:max_instruments]
        logger.info(f"Using first {len(all_instruments)} CSI300 instruments for factor calculation")
        
        # 使用Alpha158 Handler配置
        # 调整fit_start_time为更接近当前时间，确保数据可用
        fit_start_time = max("2024-01-01", start_time)
        handler_config = {
            "start_time": start_time,
            "end_time": end_time,
            "fit_start_time": fit_start_time,  # 确保有足够的历史数据，但不过早
            "fit_end_time": end_time,
            "instruments": all_instruments,
            "freq": "day",
        }
        
        # 验证数据是否存在
        logger.info(f"Verifying data availability for time range {start_time} to {end_time}...")
        # 检查沪深300指数的基本数据是否存在
        test_df = D.features(
            instruments=["SH000300"],
            fields=["$close"],
            start_time=start_time,
            end_time=end_time,
            freq="day"
        )
        logger.info(f"Test data shape for SH000300: {test_df.shape}")
        logger.info(f"Test data sample: {test_df.head()}")
        
        if test_df.empty:
            logger.warning(f"No data available for time range {start_time} to {end_time}")
            # 尝试使用2023-2024年的时间范围作为备选
            logger.info("Trying alternative time range: 2023-12-01 to 2024-03-01")
            start_time = "2023-12-01"
            end_time = "2024-03-01"
            fit_start_time = "2023-01-01"
            # 更新handler配置
            handler_config["start_time"] = start_time
            handler_config["end_time"] = end_time
            handler_config["fit_start_time"] = fit_start_time
            handler_config["fit_end_time"] = end_time
        
        # 初始化Alpha158 Handler
        logger.info(f"Initializing Alpha158 Handler with config: {handler_config}")
        handler = Alpha158(**handler_config)
        
        # 正确的数据处理流程
        logger.info("Setting up data...")
        handler.setup_data()
        
        logger.info("Fitting data processors...")
        handler.fit()
        
        logger.info("Processing data...")
        handler.process_data()
        
        # 获取因子数据
        logger.info("Fetching Alpha158 factor data...")
        factors_df = handler.fetch(data_key=handler.DK_I)
        logger.info(f"Factor data shape before removing label: {factors_df.shape}")
        
        # 去掉标签列（LABEL0）
        if 'LABEL0' in factors_df.columns:
            logger.info("Removing LABEL0 column...")
            factors_df = factors_df.drop(columns=['LABEL0'])
            logger.info(f"Factor data shape after removing label: {factors_df.shape}")
        elif 'label' in factors_df.columns:
            logger.info("Removing label column...")
            factors_df = factors_df.drop(columns=['label'])
            logger.info(f"Factor data shape after removing label: {factors_df.shape}")
        
        logger.info(f"Alpha158 factors shape: {factors_df.shape}")
        logger.info(f"Index level names: {factors_df.index.names}")
        logger.info(f"Sample index: {factors_df.index[:5]}")
        logger.info(f"Factor columns: {list(factors_df.columns[:10])}...")
        
        # 检查是否有非空值
        logger.info(f"Number of non-null values per column (first 10 columns):")
        logger.info(factors_df.count().head(10))
        
        # 检查数据示例
        logger.info("Sample factor data:")
        logger.info(factors_df.head(5))
        
        # 保存因子为固定名称的Parquet文件（单个文件）
        parquet_file = os.path.join(output_dir, "3mfactors.parquet")
        logger.info(f"Saving factors to Parquet file: {parquet_file} (overwriting if exists)...")
        
        # 使用pandas保存为Parquet格式，覆盖现有文件
        factors_df.to_parquet(parquet_file, index=True, compression='snappy', engine='pyarrow')
        
        logger.info(f"Factors saved successfully to {parquet_file}")
        logger.info("Alpha158 calculation completed successfully")
        
        return True
        
    except Exception as e:
        logger.error(f"Failed to calculate Alpha158 factors: {e}")
        import traceback
        logger.error(f"Detailed error: {traceback.format_exc()}")
        return False


if __name__ == "__main__":
    success = calculate_alpha158()
    exit(0 if success else 1)