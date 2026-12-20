
import requests
from bs4 import BeautifulSoup
import csv
import time

# Website URL
base_url = "https://books.toscrape.com/catalogue/page-1.html"

# Rating conversion
rating_map = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5
}

# Store scraped data
books_data = []

# Website request headers
headers = {
    "User-Agent": "Mozilla/5.0"
}

# Starting page
page_url = base_url

while page_url:

    print("Scraping:", page_url)

    response = requests.get(page_url, headers=headers, timeout=20)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    # Find all books on current page
    books = soup.select("article.product_pod")

    for book in books:

        # Book title
        title = book.h3.a["title"]

        # Price
        price = book.select_one(".price_color").text.strip()

        # Rating
        rating_class = book.select_one(".star-rating")["class"]
        rating_word = rating_class[1]
        rating = rating_map.get(rating_word, 0)

        # Availability
        availability = book.select_one(".availability").text.strip()

        # Book link
        link = book.h3.a["href"]
        product_url = requests.compat.urljoin(
            page_url, link
        )

        # Save information
        books_data.append({
            "Title": title,
            "Price": price,
            "Rating": rating,
            "Availability": availability,
            "URL": product_url
        })

    # Find next page
    next_link = soup.select_one("li.next a")

    if next_link:
        next_page = next_link["href"]
        page_url = requests.compat.urljoin(page_url, next_page)
        time.sleep(0.5)
    else:
        page_url = None

# Save data into CSV
with open("books_dataset.csv", "w", newline="", 
          encoding="utf-8-sig") as file:

    fieldnames = ["Title", "Price", "Rating", "Availability", "URL"]

    writer = csv.DictWriter(file, fieldnames=fieldnames)

    writer.writeheader()
    writer.writerows(books_data)

print("\nScraping completed successfully!")
print("Total books collected:", len(books_data))
print("Dataset saved as books_dataset.csv")
