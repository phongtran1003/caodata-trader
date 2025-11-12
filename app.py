from fastapi import FastAPI
import requests
from bs4 import BeautifulSoup
from fastapi.responses import JSONResponse

app = FastAPI(title="Investing.com Economic Calendar API")

@app.get("/economic-calendar")
def get_economic_calendar():
    url = "https://vn.investing.com/economic-calendar/"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/120.0.0.0 Safari/537.36"
    }

    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, "lxml")

    table = soup.find("table", id="economicCalendarData")
    if not table:
        return JSONResponse(content={"error": "Không tìm thấy bảng dữ liệu"}, status_code=404)

    data = []
    rows = table.find_all("tr", class_="js-event-item")
    for row in rows:
        time = row.find("td", class_="js-time").text.strip()
        currency = row.find("td", class_="flagCur").text.strip()
        
        importance_td = row.find("td", class_="sentiment")
        if importance_td:
            full_bulls = len(importance_td.find_all("i", class_="grayFullBullishIcon"))
            importance = full_bulls
        else:
            importance = 0
        
        event = row.find("td", class_="event").text.strip()
        actual = row.find("td", class_="act").text.strip()
        forecast = row.find("td", class_="fore").text.strip()
        previous = row.find("td", class_="prev").text.strip()

        data.append({
            "time": time,
            "currency": currency,
            "importance": importance,
            "event": event,
            "actual": actual,
            "forecast": forecast,
            "previous": previous
        })

    return {"data": data}
