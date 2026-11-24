# https://www.baostock.com/mainContent?file=stockKData.md
from tests.stock_cli.aid_func import save_to_csv, read_from_csv
from datetime import datetime, timedelta
from pdb import main
import sys

import baostock as bs
import pandas as pd
from pathlib import Path


def main(code = "sz.000059", days=10, load_baostock=False):
    #### 结果集输出到csv文件 ####   
    end_date = datetime.now()
    start_date = end_date - pd.Timedelta(days=days)  # 过去一年的数据
    end_date = end_date.strftime("%Y-%m-%d")
    start_date = start_date.strftime("%Y-%m-%d")    
    df = None
    if not load_baostock:
        df = read_from_csv(code)
        if not df.empty:
            if "date" in df.columns:
                # check if the last date in the dataframe is equal to the end_date
                if df['date'].iloc[-1] == end_date:
                    print(f"Data for {code} is already up to date until {end_date}. Skipping query.")
                    print(df.tail(5))
    else:
        #### 登陆系统 ####
        lg = bs.login()
        # 显示登陆返回信息
        print('login respond error_code:'+lg.error_code)
        print('login respond  error_msg:'+lg.error_msg)
        #### 获取沪深A股历史K线数据 ####
# 详细指标参数，参见“历史行情指标参数”章节；“分钟线”参数与“日线”参数不同。“分钟线”不包含指数。
# frequency：数据类型，默认为d，日k线；d=日k线、w=周、m=月、5=5分钟、15=15分钟、30=30分钟、60=60分钟k线数据，不区分大小写；指数没有分钟线数据；周线每周最后一个交易日才可以获取，月线每月最后一个交易日才可以获取。
# 分钟线指标：date,time,code,open,high,low,close,volume,amount,adjustflag
# 周月线指标：date,code,open,high,low,close,volume,amount,adjustflag,turn,pctChg
# adjustflag	复权状态(1：后复权， 2：前复权，3：不复权）	
# turn	换手率	[指定交易日的成交量(股)/指定交易日的股票的流通股总股数(股)]*100%
# tradestatus	交易状态(1：正常交易 0：停牌）	
# pctChg	涨跌幅（百分比）	日涨跌幅=[(指定交易日的收盘价-指定交易日前收盘价)/指定交易日前收盘价]*100%
# peTTM	滚动市盈率	(指定交易日的股票收盘价/指定交易日的每股盈余TTM)=(指定交易日的股票收盘价*截至当日公司总股本)/归属母公司股东净利润TTM
# pbMRQ	市净率	(指定交易日的股票收盘价/指定交易日的每股净资产)=总市值/(最近披露的归属母公司股东的权益-其他权益工具)
# psTTM	滚动市销率	(指定交易日的股票收盘价/指定交易日的每股销售额)=(指定交易日的股票收盘价*截至当日公司总股本)/营业总收入TTM
# pcfNcfTTM	滚动市现率	(指定交易日的股票收盘价/指定交易日的每股现金流TTM)=(指定交易日的股票收盘价*截至当日公司总股本)/现金以及现金等价物净增加额TTM
        rs = bs.query_history_k_data_plus(code,
            "date,code,open,high,low,close,volume,amount",
            start_date=start_date, end_date=end_date,
            frequency="5", adjustflag="3")
        print('query_history_k_data_plus respond error_code:'+rs.error_code)
        print('query_history_k_data_plus respond  error_msg:'+rs.error_msg)

        #### 打印结果集 ####
        data_list = []
        while (rs.error_code == '0') & rs.next():
            # 获取一条记录，将记录合并在一起
            data_list.append(rs.get_row_data())
        df = pd.DataFrame(data_list, columns=rs.fields)

        #### 登出系统 ####
        bs.logout()

        if not df.empty:
            print(df.describe())

            #### 结果集输出到csv文件 ####   
            save_to_csv(df,  code, preffix="k5min-")

    
if __name__ == "__main__":
    # main('sh.603353')  # Example stock code for testing
    # main('sz.000938')  # 紫光股份
    # main('sz.002716')  # 湖南白银
    # main('SZ.002378', years=20, load_baostock=True)  # 章源钨业
    # main('sh.600900', years=20, load_baostock=True)  # 长江电力
    # main('sz.000977', years=20, load_baostock=True)  #  浪潮信息
    main('sh.603259', days=20, load_baostock=True)  #  药明康德
    
    # print("Starting k_daily.py script...", sys.argv)
    # if len(sys.argv) != 2:
    #     print("Usage: python3 k_daily.py <stock_code>")
    # else:
    #     code = sys.argv[1]
    #     # Call the main logic with the provided stock code
    #     main(code)