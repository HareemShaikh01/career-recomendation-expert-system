# jobs_api.py

import requests

APP_ID = "c50a1cff"
APP_KEY = "4bd0559599e2a7bd752bd34cec28e7b6"


def fetch_jobs(career):

    url = (
        f"https://api.adzuna.com/v1/api/jobs"
        f"/us/search/1"
    )

    params = {
        "app_id": APP_ID,
        "app_key": APP_KEY,
        "results_per_page": 5,
        "what": career,
        "content-type": "application/json"
    }

    response = requests.get(url, params=params)

    data = response.json()

    jobs = []

    for job in data.get("results", []):

        jobs.append({
            "title": job.get("title"),
            "company": job.get("company", {}).get("display_name"),
            "location": job.get("location", {}).get("display_name"),
            "url": job.get("redirect_url")
        })

    return jobs

if __name__ == "__main__":

    careers = [

        "Machine Learning Engineer",
        "NLP Engineer",
        "Computer Vision Engineer",
        "Data Scientist",
        "Data Analyst",
        "Backend Software Engineer",
        "Frontend Developer",
        "Full Stack Developer",
        "Cybersecurity Analyst",
        "Database Administrator",
        "Cloud Engineer",
        "Mobile App Developer",
        "Game Developer",
        "DevOps Engineer",
        "General Software Developer",
    ]

    for career in careers:

        print("\n" + "=" * 60)
        print("CAREER:", career)
        print("=" * 60)

        jobs = fetch_jobs(career)

        if not jobs:
            print("❌ No jobs found")
            continue

        for job in jobs:

            print(f"\n🧠 Title: {job['title']}")
            print(f"🏢 Company: {job['company']}")
            print(f"📍 Location: {job['location']}")
            print(f"🔗 URL: {job['url']}")