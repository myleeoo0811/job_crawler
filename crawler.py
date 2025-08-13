# @Version : 1.0
# @Author  : Leo
# @File    : crawler.py
# @Time    : 2025/7/22 22:50
import requests
import json
import lxml
import re
from bs4 import BeautifulSoup
from lxml import etree
if __name__ == '__main__':
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36'
    }
    url = 'http://purepen.com/sgyy/'
    response = requests.get(url, headers=headers)
    response.encoding = 'gbk'
    page_text = response.text
    tree = etree.HTML(page_text)
    title_list = tree.xpath('//table[@cellpadding="3"]//tr')
    all_title = []
    for title in title_list:
        title_text = title.xpath('./td[2]/a/text()')[0]
        all_title.append(title_text)
    print(all_title)



