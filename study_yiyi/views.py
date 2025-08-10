from django.shortcuts import render,redirect
from .auto_crawl import *
import os
import csv

# Create your views here.
def home(request): 
    return render(request, 'home.html')
def auto_crawl(request):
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
    return redirect('home')


from django.http import JsonResponse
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
    # chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option("useAutomationExtension", False)
    # Thay thế bằng tên profile thực tế của bạn (thường là "Default" hoặc "Profile 1")
    chrome_options.add_argument("user-data-dir=C:/Users/ADMIN/AppData/Local/Google/Chrome/User Data")
    chrome_options.add_argument("profile-directory=Default")  # Hoặc "Profile 1", "Profile 2"
    # 1. Khai bao bien browser
    driver  = webdriver.Chrome(options=chrome_options)
    driver.maximize_window()
    driver.get("https://public.tableau.com")
    driver.get(f"{link}")
    return driver
def refresh_tableau(request):
    driver = initialize_driver("https://public.tableau.com/views/test_sheet_localtablaeu/Sheet1?:language=en-US&publish=yes&:sid=&:redirect=auth&:display_count=n&:origin=viz_share_link")
    sleep(5)
    try:
        connecxion = driver.find_element(By.CSS_SELECTOR, 'button[class*="_signIn"]')
        connecxion.click()
        sleep(10)

        resquestt = driver.find_element(By.CSS_SELECTOR,'button[aria-label="Demander l’actualisation des données"]')
        if resquestt.text == 'Demander l’actualisation des données':
            resquestt.click()
        sleep(5)
        driver.refresh()
        driver.quit()
        print('Refresh sucess')
        return JsonResponse({"status": "success", "message": "Tableau data refreshed."})
    except Exception as e:
        print(e)
        driver.quit()
        return JsonResponse({"status": "error", "message": "Failed to refresh data."})

def Tableau(request):
    return render(request, 'Tableau.html')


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
    # chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option("useAutomationExtension", False)
    # Thay thế bằng tên profile thực tế của bạn (thường là "Default" hoặc "Profile 1")
    chrome_options.add_argument("user-data-dir=C:/Users/ADMIN/AppData/Local/Google/Chrome/User Data Selenium")
    chrome_options.add_argument("profile-directory=Default")  # Hoặc "Profile 1", "Profile 2"
    # 1. Khai bao bien browser
    driver  = webdriver.Chrome(options=chrome_options)
    driver.maximize_window()
    driver.get("https://public.tableau.com")
    driver.get(f"{link}")
    return driver
def refresh_tableau(request):
    driver = initialize_driver("https://public.tableau.com/views/Chart_tablaeu/Barchart?:language=en-US&:sid=&:redirect=auth&:display_count=n&:origin=viz_share_link")
    sleep(5)
    try:
        connecxion = driver.find_element(By.CSS_SELECTOR, 'button[class*="_signIn"]')
        connecxion.click()
        sleep(10)

        resquestt = driver.find_element(By.CSS_SELECTOR,'button[aria-label="Demander l’actualisation des données"]')
        if resquestt.text == 'Demander l’actualisation des données':
            resquestt.click()
        sleep(5)
        driver.refresh()
        driver.quit()
        print('Refresh sucess')
        return JsonResponse({"status": "success", "message": "Tableau data refreshed."})
    except Exception as e:
        print(e)
        driver.quit()
        return JsonResponse({"status": "error", "message": "Failed to refresh data."})

