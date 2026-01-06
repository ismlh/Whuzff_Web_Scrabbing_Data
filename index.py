import requests
from bs4 import BeautifulSoup
import time
import csv

# ================== USER INPUT ==================
choice = input("Search For All Jobs : (Y) Other Char For Specific Job : ").strip().upper()

BASE_URL = "https://wuzzuf.net/saudi/search/jobs/"
params = {"start": 0}  # للـ pagination

if choice != "Y":
    job_name = input("Enter Job : ").strip()
    params["q"] = job_name

# ================== SCRAPING FUNCTION ==================
def getJobsFromSoup(soup):
    jobsData = []

    jobs = soup.find_all("div", class_="css-ghe2tq")
    for job in jobs:
        # Job title & link
        a_tag = job.select_one("h2.css-193uk2c a")
        jobTitle = a_tag.text.strip() if a_tag else None
        jobLink = a_tag.get("href") if a_tag else None

        # Company block
        company_block = job.find("div", class_="css-1k5ee52")

        companyName = None
        companyLocation = None
        datePosted = None

        if company_block:
            companyName_tag = company_block.find("a")
            if companyName_tag:
                companyName = companyName_tag.text.strip()

            companyLocation_tag = company_block.find("span", class_="css-16x61xq")
            if companyLocation_tag:
                companyLocation = companyLocation_tag.text.strip()

            datePosted_tag = company_block.find("div", class_="css-eg55jf")
            if datePosted_tag:
                datePosted = datePosted_tag.text.strip()

        # Work Type block
        workType = None
        Skills = None
        workType_block = job.find("div", class_="css-1rhj4yg")
        if workType_block:
            spans = workType_block.select("div.css-5jhz9n span")
            if spans:
                workType = " | ".join(span.text.strip() for span in spans)

            childrens = workType_block.find_all("div", recursive=False)
            if len(childrens) > 1:
                second_child = childrens[1]
                Skills = [a.get_text(strip=True) for a in second_child.find_all("a")]

        jobsData.append({
            "Job Title": jobTitle,
            "Company Name": companyName,
            "Company Location": companyLocation,
            "Date Posted": datePosted,
            "Work Type": workType,
            "Skills": Skills,
            "Job Link": jobLink
        })

    return jobsData

# ================== PAGINATION ==================
all_jobs = []
headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
page = 0
while True:
    params["start"] = page * 15  # 15 jobs per page
    response = requests.get(BASE_URL, params=params, headers=headers)
    response.raise_for_status()
    soup = BeautifulSoup(response.content, "lxml")

    jobs_on_page = getJobsFromSoup(soup)
    if not jobs_on_page:
        break  # وصلنا لنهاية الصفحات
    all_jobs.extend(jobs_on_page)
    print(f"✅ Page {page+1} scraped, total jobs: {len(all_jobs)}")
    
    page += 1

print(f"\nTotal jobs scraped: {len(all_jobs)}")
print(all_jobs[0])


# ================== SAVE TO CSV ==================
with open("jobs_data.csv", "w", newline="", encoding="utf-8-sig") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=[
            "Job Title",
            "Company Name",
            "Company Location",
            "Date Posted",
            "Work Type",
            "Skills",
            "Job Link"
        ]
    )
    writer.writeheader()
    writer.writerows(all_jobs)

print(f"✅ {len(all_jobs)} jobs saved successfully to jobs_data.csv")