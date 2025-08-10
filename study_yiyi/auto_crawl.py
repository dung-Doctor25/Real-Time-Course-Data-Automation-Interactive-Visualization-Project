from selenium import webdriver
from time import sleep
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options

def initialize_driver(link):
    # Cấu hình Chrome Options
    chrome_options = Options()
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")  # Giảm nhận diện bot
    chrome_options.add_experimental_option("prefs", {
        "profile.default_content_setting_values.notifications": 2  # 2 = Chặn thông báo
    })
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option("useAutomationExtension", False)
    driver  = webdriver.Chrome(options=chrome_options)
    driver.maximize_window()
    driver.get(f"{link}")
    return driver

def get_links(driver):
    links = driver.find_elements(By.CSS_SELECTOR,'div[class="cds-ProductCard-header"]:nth-child(1) a')
    links = [i.get_attribute('href') for i in links]
    with open('links.txt','a',encoding='utf-8') as f:
        f.writelines(f'{i}\n' for i in links)      


import pandas as pd
import gspread
from gspread_dataframe import set_with_dataframe
from oauth2client.service_account import ServiceAccountCredentials
def writer_to_sheet():
    # Định nghĩa phạm vi quyền truy cập
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]

    # Đọc thông tin xác thực từ file JSON
    creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)

    # Kết nối với Google Sheets
    client = gspread.authorize(creds)

    # Mở Google Sheet bằng tên hoặc URL
    spreadsheet = client.open_by_url("https://docs.google.com/spreadsheets/d/1mmwrPf7zERW7YTs5RrbR8yuwP5zT7ZfVm-v9ec_eX8M/edit?usp=sharing")  # Đổi thành tên file thực tế

    # Chọn sheet thứ 2
    worksheet = spreadsheet.get_worksheet(1)  # Index 1 = Sheet thứ 2

    # Đọc dữ liệu từ CSV vào DataFrame
    df = pd.read_csv("data/course_data.csv")

    # Ghi DataFrame vào Google Sheet
    set_with_dataframe(worksheet, df)

    print("Dữ liệu đã được đẩy lên Google Sheets thành công! ✅")


import json
import os
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException, TimeoutException
import re

def manage_file_parts(olympus, parent_folder, pagesource,datajs, max_lines=4):
    """
    Hàm quản lý việc chia file thành các thư mục part_X khi đạt giới hạn số dòng
    
    Args:
        olympus (str): Thư mục gốc
        parent_folder (str): Tên thư mục cha (Mycourse_X)
        output_file (str): Tên file đầu ra (page_source.txt hoặc course_data.json)
        data (str or dict): Dữ liệu cần ghi (text hoặc dictionary JSON)
        max_lines (int): Số dòng tối đa trong mỗi file, mặc định là 1000
    """
    # Đếm số thư mục part_X hiện có
    part_num = 1
    output_txt = "page_source.txt"
    output_json = "course_data.json"
    while True:
        part_folder = f"part_{part_num}"
        current_path = os.path.join(olympus, part_folder)
        if not os.path.exists(current_path):
            break
        subfolders = [name for name in os.listdir(current_path)
                  if os.path.isdir(os.path.join(current_path, name))]
        print('subfolders',subfolders)
        if len(subfolders) > max_lines:  
            print('subfolders_len',len(subfolders),part_num)
            part_num += 1
        else:
            break 

    # Tạo thư mục part_X
    current_path = os.path.join(olympus, part_folder)
    os.makedirs(current_path, exist_ok=True)  

    # Ghi dữ liệu vào file
    final_path_txt = os.path.join(olympus, f"part_{part_num}", parent_folder, output_txt)
    final_path_json = os.path.join(olympus, f"part_{part_num}", parent_folder, output_json)   
    os.makedirs(os.path.dirname(final_path_txt), exist_ok=True)
    os.makedirs(os.path.dirname(final_path_json), exist_ok=True)
    with open(final_path_txt, 'w', encoding='utf-8') as f:
        f.write(pagesource + '\n')  # Thêm ký tự xuống dòng cho text

    # Nếu là file mới, tạo list và thêm data
    with open(final_path_json, 'w', encoding='utf-8') as f:
        json.dump([datajs], f, ensure_ascii=False, indent=4)
    return final_path_json


def scrape_course_data(driver, id, link):
    try:
        olympus = 'data'
        parent_folder = f"Mycourse_{id}"
        course_id = f'Course_{id}'

        # Lấy tiêu đề khóa học
        try:
            title = driver.find_element(By.CSS_SELECTOR, 'h1').text
        except NoSuchElementException:
            title = "Không tìm thấy tiêu đề"

        # Lấy mô tả
        try:
            descr = driver.find_element(By.CSS_SELECTOR, 'div[class="css-12wvpfc"]').text
        except NoSuchElementException:
            descr = "Không có mô tả"

        # Lấy số lượng đăng ký
        try:
            quantity = driver.find_element(By.CSS_SELECTOR, 'div[class="css-1qi3xup"]').text
            match = re.search(r"\d{1,3}(?:,\d{3})*", quantity)
            if match:
                num_str = match.group()
                quantity = int(num_str.replace(",", ""))
        except NoSuchElementException:
            quantity = "Không có thông tin số lượng"

        # Lấy các thông tin khác
        try:
            infos = [
                inf.text.split('\n') for inf in driver.find_elements(By.CSS_SELECTOR, 'div[class="css-6mrk5o"]')
            ]
            rate = infos[1][0]
            match = re.search(r"\d{1,3}(?:,\d{3})*", infos[1][1])
            if match:
                num_str = match.group()
                num = int(num_str.replace(",", ""))
            else:
                num = []
            level = infos[2][0]
        except NoSuchElementException:
            infos = []

        # Kiểm tra nút "Xem thêm"
        try:
            view_more = driver.find_element(By.CSS_SELECTOR, 'ul[class="css-yk0mzy"] button')
            view_more.click()
        except:
            print('Không có nút "Xem thêm"')

        # Lấy danh sách "Bạn sẽ học được gì"
        try:
            what_learn = driver.find_element(By.CSS_SELECTOR, 'ul[class="cds-9 css-7avemv cds-10"]').text.split('\n')
        except NoSuchElementException:
            what_learn = []

        # Lấy danh sách kỹ năng
        try:
            skills = driver.find_element(By.CSS_SELECTOR, 'ul[class="css-yk0mzy"]').text.split('\n')
        except NoSuchElementException:
            skills = []

        # Tạo dictionary chứa dữ liệu
        course_data = {
            'id': course_id,
            "title": title,
            "description": descr,
            "quantity_member": quantity,
            "info_sections": infos,
            'rate': rate,
            'number_rating': num,
            'level': level,
            "what_you_will_learn": what_learn,
            "skills": skills,
            'link': link
        }

        # Sử dụng hàm manage_file_parts để lưu dữ liệu
        path = manage_file_parts(olympus, parent_folder,driver.page_source,course_data)

        print(f"Dữ liệu đã được lưu vào {path}")
        return course_data
    except Exception as e:
        print(f"Lỗi xảy ra: {e}")
        return None


import pandas as pd
import os

def update_csv(csv_file, new_data):
    """
    Cập nhật file CSV bằng Pandas.
    
    - Nếu file CSV chưa tồn tại, tạo mới và ghi dữ liệu.
    - Nếu file đã có, hợp nhất dữ liệu mới và cũ, tránh trùng ID.
    
    :param csv_file: Đường dẫn file CSV.
    :param new_data: Danh sách dictionary chứa dữ liệu mới.
    """
    fieldnames = ["id", "title", "description", "quantity_member", 
                  "info_sections", "rate", "number_rating", "level", 
                  "what_you_will_learn", "skills", "link"]
    
    # Kiểm tra file có tồn tại không
    if os.path.exists(csv_file):
        # Đọc dữ liệu cũ từ CSV
        df_old = pd.read_csv(csv_file, dtype={"id": str})
    else:
        df_old = pd.DataFrame(columns=fieldnames)

    # Chuyển danh sách dữ liệu mới thành DataFrame
    df_new = pd.DataFrame(new_data)

    # Hợp nhất dữ liệu, tránh trùng ID (ưu tiên dữ liệu mới)
    df_combined = pd.concat([df_old, df_new]).drop_duplicates(subset=["link"], keep="last")

    # Ghi đè lại file CSV
    df_combined.to_csv(csv_file, index=False, encoding="utf-8")

    print(f"✅ Cập nhật {csv_file} thành công! ({len(df_new)} dòng mới)")

def get_links(driver):
    # Get links from the webpage
    links = driver.find_elements(By.CSS_SELECTOR, 'div[class="cds-ProductCard-header"]:nth-child(1) a')
    links = [i.get_attribute('href') for i in links]
    
    # Read existing links from the file into a set
    try:
        with open(r'D:\virtual environment\Study_course_app\STUDY_COURSE_APP\links.txt', 'r', encoding='utf-8') as f:
            existing_links = set(line.strip() for line in f)
    except FileNotFoundError:
        existing_links = set()  # If file doesn't exist, start with an empty set
    
    # Filter out duplicates and collect new links
    new_links = [link for link in links if link not in existing_links]
    
    # Append new links to the file
    with open(r'D:\virtual environment\Study_course_app\STUDY_COURSE_APP\links.txt', 'a', encoding='utf-8') as f:
        f.writelines(f'{link}\n' for link in new_links)
    print(f"New links added!!!")

# -------IMPORT TO DATABASE -------
import pandas as pd
from .models import Course, Level, Information

def import_to_database(csv_file):
    df = pd.read_csv(csv_file)

    for _, row in df.iterrows():
        # Tìm hoặc tạo level
        level_name = row['level'] if pd.notna(row['level']) else "Unknown"
        level_obj, _ = Level.objects.get_or_create(name=level_name)
        print(f"Level: {level_obj.name}")
        # Tạo hoặc cập nhật course
        course_obj, _ = Course.objects.update_or_create(
            id=row['id'],
            defaults={
                'title': row['title'],
                'description': row['description'],
                'quantity_member': int(row['quantity_member']) if pd.notna(row['quantity_member']) else 0,
                'info_sections': eval(row['info_sections']) if pd.notna(row['info_sections']) else {},
                'rate': row['rate'] if pd.notna(row['rate']) else None,
                'number_rating': int(row['number_rating']) if pd.notna(row['number_rating']) else 0,
                'what_you_will_learn': eval(row['what_you_will_learn']) if pd.notna(row['what_you_will_learn']) else [],
                'skills': eval(row['skills']) if pd.notna(row['skills']) else [],
                'level': level_obj,
            }
        )

        # Tạo hoặc cập nhật link trong Information
        Information.objects.update_or_create(
            course=course_obj,
            defaults={'link': row['link']}
        )

    print(f"✅ Dữ liệu từ {csv_file} đã được import vào database thành công!")

def auto_crawl_core():
    driver = initialize_driver("https://www.coursera.org/courses?query=data%20science&topic=Computer%20Science&topic=Business&topic=Language%20Learning&topic=Data%20Science&topic=Information%20Technology&page=1")
    for i in range(1,4):
        driver.get("https://www.coursera.org/courses?query=data%20science&topic=Computer%20Science&topic=Business&topic=Language%20Learning&topic=Data%20Science&topic=Information%20Technology&page={i}")
        get_links(driver)
    # driver.quit()    
    with open(r'D:\virtual environment\Study_course_app\STUDY_COURSE_APP\links.txt','r',encoding='utf-8') as f:
        links = [i.strip() for i in f.readlines()]

    # Biến lưu toàn bộ dữ liệu
    course_list = []
    # driver = initialize_driver(links[0])# phần này trước dùng là do ở trên không có initialize_driver
    driver.get(links[0])
    for index,i in enumerate(links[:5]):#THỬ ĐÃ SỬA SAU
        driver.get(i)
        course_data  = scrape_course_data(driver,index,i)
        if course_data:
            course_list.append(course_data)
    # Đường dẫn file CSV
    csv_file = r"D:\virtual environment\Study_course_app\STUDY_COURSE_APP\data\course_data.csv"
    driver.quit()
    update_csv(csv_file, course_list)
    import_to_database(csv_file)
    #Viết dữ liệu lên sheet
    writer_to_sheet()
    print(f"Dữ liệu đã được cập nhật vào {csv_file}")    
