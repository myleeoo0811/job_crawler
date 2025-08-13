# @Version : 1.0
# @Author  : Leo
# @File    : operations.py
# @Time    : 2025/7/25 18:45
#import libraries
import time
import random
import selenium
import json
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver import ChromeOptions, ActionChains
from concurrent.futures import ThreadPoolExecutor, as_completed
import pandas as pd

#bro configure
service = Service(executable_path='chromedriver.exe')
option = ChromeOptions()
option.add_experimental_option("excludeSwitches", ["enable-automation"])
option.add_argument("--disable-blink-features=AutomationControlled")  # Avoid detection
option.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36")
#receive user input
job_keyword = input("Enter the job keyword: ")

#prepare url
url = f'https://www.linkedin.com/jobs/search/?geoId=105117694&keywords={job_keyword}&origin=JOBS_HOME_SEARCH_BUTTON&refresh=true'
bro = webdriver.Chrome(service=service, options=option)

#open browser
def open_browser(url=url, bro=bro):
    bro.get(url)
    #-wait for page to load
    bro.implicitly_wait(15)
     #-maximize window
    bro.maximize_window()

#automatic login
def auto_login(bro):
    button_login = bro.find_element(By.XPATH, '//*[@id="base-contextual-sign-in-modal"]/div/section/div/div/div/div[2]/button')
    button_login.click()
    button_input_email = bro.find_element(By.ID,'base-sign-in-modal_session_key')
    button_input_email.click()
    button_input_email.send_keys('myleeoo0811@gmail.com')
    button_input_password = bro.find_element(By.ID,'base-sign-in-modal_session_password')
    button_input_password.click()
    button_input_password.send_keys('628715Lqy.')
    button_submit = bro.find_element(By.XPATH, '//*[@id="base-sign-in-modal"]/div/section/div/div/form/div[2]/button')
    button_submit.click()

#save cookies
def save_cookies(bro):
    cookies = bro.get_cookies()
    with open('Cookie.json', 'w') as f:
        json.dump(cookies, f)

#load cookies
def load_cookies(bro,url):
    with open("Cookie.json", "r", encoding='utf-8') as f:
        cookies = json.load(f)
    bro.get(url)
    for cookie in cookies:
        # 修复 sameSite 字段异常
        if "sameSite" in cookie:
            if cookie["sameSite"] not in ["Strict", "Lax", "None"]:
                del cookie["sameSite"]

        # 避免非法字段
        cookie.pop('expiry', None)  # 有时 expiry 字段也出错

        try:
            bro.add_cookie(cookie)
        except Exception as e:
            print(f"跳过一个 cookie，因添加失败: {e}")


#scroll_down
def drag_down(bro):
    try:
        scrollable_div = bro.find_element(By.CLASS_NAME, 'KPYdXFmapoIdUXXqYrOIiQMNsISbDuMWMCDzCA')
        actions = ActionChains(bro)

        for _ in range(5):  # 拖动5次
            actions.move_to_element(scrollable_div).click_and_hold().move_by_offset(0, 300).release().perform()
            print("拖动一次")
            time.sleep(random.uniform(1, 3))

    except Exception as e:
        print(f"ActionChains 拖动失败: {e}")

#scroll_job_list_by_class
def scroll_down(bro, scroll_times=3, pause_time=2):
    try:
        scrollable_div = bro.find_element(By.CLASS_NAME, 'scaffold-layout__list')

        for i in range(scroll_times):
            bro.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", scrollable_div)
            print(f"[滚动] 第 {i+1} 次")
            time.sleep(random.uniform(pause_time, 4))
    except Exception as e:
        print(f"[错误] 滚动失败: {e}")

#human like pause
def human_pause(bro):
    ActionChains(bro).move_by_offset(random.randint(-10, 10), random.randint(-10, 10)).perform()
    time.sleep(random.uniform(2, 5))

#global job list variable
jobs = []
job_links = []

#get job titles&links
def get_job_titles_links(bro, job_keyword, page_num):
    if page_num == 0:
        job_links_general = f'https://www.linkedin.com/jobs/search/?currentJobId=%d&geoId=105117694&keywords={job_keyword}&origin=JOBS_HOME_SEARCH_BUTTON&refresh=true'
    else:
        job_links_general = f'https://www.linkedin.com/jobs/search/?currentJobId=%d&geoId=105117694&keywords={job_keyword}&origin=JOBS_HOME_SEARCH_BUTTON&refresh=true&start={page_num}'
    lis = bro.find_elements(By.XPATH, '//li[contains(@class, "occludable-update")]')

    for li in lis:
        try:
            id_str = li.get_attribute('data-occludable-job-id')
            print(id_str)
            if not id_str:
                continue
            id_num = int(id_str)
            job_link = job_links_general % id_num
            job_links.append(job_link)
            print(job_link)

            try:
                title_name = li.find_element(By.TAG_NAME, 'strong').text.strip()
                print(title_name)
            except:
                title_name = 'N/A'


            print(f'{title_name}爬取成功。')

        except Exception as e:
            print(f"Error parsing job: {e}")

    print(f'共爬取到：{len(job_links)}个job')

#split page crawl
def split_page_crawl(bro, job_keyword, total_page):
    try:
        with open("progress.txt", "r") as f:
            start_page = int(f.read().strip())
    except:
        start_page = 0

    for i in range(start_page, total_page + 1):
        page_num = i * 25
        page_url = f'https://www.linkedin.com/jobs/search/?geoId=105117694&keywords={job_keyword}&origin=JOBS_HOME_SEARCH_BUTTON&refresh=true'
        if page_num > 0:
            page_url += f"&start={page_num}"

        print(f"\n===== 正在爬取第 {i + 1} 页 ({page_url}) =====")

        bro = webdriver.Chrome(service=service, options=option)


        bro.get("https://www.linkedin.com")
        bro.maximize_window()
        load_cookies(bro, "https://www.linkedin.com")
        time.sleep(random.uniform(4, 10))
        bro.get(page_url)
        bro.implicitly_wait(15)
        scroll_down(bro, scroll_times=3)
        # open_browser(url)
        # load_cookies(bro,url)

        try:
            get_job_titles_links(bro, job_keyword, page_num)
            get_job_info(bro)
            save_jobs_to_csv(f"da_page_backup{i}.csv")
            job_links.clear()
            with open("progress.txt", "w") as f:
                f.write(str(i + 1))
            time.sleep(random.uniform(5, 10))
        except:
            print("Error in spliting page")
        finally:
            bro.quit()
            if page_num < (total_page + 1)* 25:
                time.sleep(random.uniform(400, 680))

#specific job info
def get_job_info(bro):

    for link in job_links:
        i = job_links.index(link)
        try:
            bro.get(link)
            time.sleep(random.uniform(8, 15))
            scroll_down(bro,scroll_times=1)
            time.sleep(random.uniform(3, 9))
        except Exception as e:
            print(f"无法打开链接 {link}: {e}")
            continue

        try:
            title = bro.find_element(By.XPATH, '//h1[contains(@class, "t-24")]').text.strip()
        except:
            title = 'N/A'
        try:
            spans = bro.find_elements(By.XPATH, '//div[contains(@class, "description-container")]//span')
        except:
            spans = []
        try:
            location = spans[1].text.strip() if spans and len(spans) > 1 else 'N/A'
        except:
            location = 'N/A'
        try:
            posted_time = spans[5].text.strip() if spans and len(spans) > 1 else 'N/A'
        except:
            posted_time = 'N/A'
        try:
            apply_number = spans[-6].text.strip() if spans and len(spans) > 1 else 'N/A'
        except:
            apply_number = 'N/A'
        try:
            job_description = bro.find_element(By.ID, 'job-details').text.strip()
        except:
            job_description = 'N/A'

        job_data = {
            "titles": title,
            "links": link,
            "location": location,
            "posted_time": posted_time,
            "job_description": job_description,
            "apply_number": apply_number
        }
        jobs.append(job_data)
        print(f"第 {i+1} 条职位信息爬取成功。")
        time.sleep(random.uniform(8, 15))


#save jobs to csv
def save_jobs_to_csv(filename="da_jobs.csv"):
    df = pd.DataFrame(jobs)
    df.to_csv(filename, index=False, encoding='utf-8-sig')
    print(f"已保存 {len(jobs)} 条职位数据到 {filename}")
