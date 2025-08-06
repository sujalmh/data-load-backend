import requests
import time
# Constants
base_url = "https://online.vtu.ac.in/student/my-learning-video-completed"
course_id = 1716
enrollment_id = 111221
cookie_header = {
    "Cookie": "laravel_cookie_consent=1; _ga=GA1.1.377898140.1753854710; _ga_KE6ZZK8CJR=GS2.1.s1753858629$o2$g1$t1753859149$j60$l0$h137650405;XSRF-TOKEN=eyJpdiI6IlpKQTFWcXhwSkdSNS9UOEp5bnRVS2c9PSIsInZhbHVlIjoibGpoYUNrZFhGSXc5RkgzWjUyazNrRHJUWnR6K0w3aFVWUHB0aFNkbFVXTkptdDQxZlA0eDJ5dHYvT0JqVGdLYW96T1dsV1RFTDJkaGRQU3A2WGJyR1F1cHN4NjBZTldMUTBzM1JDT2ZWQ3BmR0lDWWVDVE1uK0d0MDRzSmRyREIiLCJtYWMiOiJmYjdjNjFhNGI5NzE2NmEyMzc3NjEzNjBlNDM5NzkxMDEyNjU4MmY5YmUxMzkxNDM5Y2QxM2ZiOTJmNmY5YzE4IiwidGFnIjoiIn0%3D; vtu_online_session=eyJpdiI6IlFua0U1blVqVDFyKzBiblZUd0NHbmc9PSIsInZhbHVlIjoiZUNtVUZWSnNqTHkxOGF3bGhlejF0U0dmOWdTYVMva2J2YytMOFZ2czBFVERkYTVDWk94dnNiMjR1MGxlTzlUeVlxSkpWajVKT1BMRWhZR21kZVlkUmJnNFVCc3puZXN0VEp3MzlpZlk5aU1IWTIxWCt5cUNFRTVYNm5NWHc4WUwiLCJtYWMiOiJmZjMwYjZiYTlhYmM0MjhjZTQ4NTA1MjhlNjE5NmFmMTkyZDM4NDk0NzA2MDRhYzYzMTliZWE0MDY3MDk0YTY4IiwidGFnIjoiIn0%3D",
    "X-Requested-With": "XMLHttpRequest",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": "*/*",
    "Sec-Ch-Ua-Platform": "\"Windows\"",
    "Sec-Ch-Ua": "\"Not.A/Brand\";v=\"99\", \"Chromium\";v=\"136\"",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
    "Sec-Ch-Ua-Mobile": "?0",
    "Sec-Fetch-Site": "same-origin",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Dest": "empty",
    "Referer": "https://online.vtu.ac.in/student/my-course/advanced-computer-networks?lecture_uuid=df29b91f-ceed-4836-b348-4a7a51b2e3c6",
    "Accept-Encoding": "gzip, deflate, br",
    "Priority": "u=4, i",
    "Connection": "keep-alive"
}
for lecture_id in range(65879, 65820, -1):  # 65885 inclusive
    time.sleep(10)
    params = {
        "course_id": course_id,
        "lecture_id": lecture_id,
        "enrollment_id": enrollment_id
    }

    response = requests.get(base_url, headers=cookie_header, params=params)
    print(f"Lecture ID {lecture_id} -> Status: {response.status_code}, Response: {response.text[:200]}")
