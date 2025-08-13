# @Version : 1.0
# @Author  : Leo
# @File    : main.py
# @Time    : 2025/8/5 15:42
import time
import selenium
import json
from crawler.linkdin_crawl import operations
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver import ChromeOptions


# operations.auto_login(bro)
# operations.save_cookies(bro)
operations.open_browser()
operations.split_page_crawl(operations.bro, operations.job_keyword, 4)
operations.save_jobs_to_csv(filename='da_jobs.csv')
