''' This script uses Playwright to scrape quotes from the website "https://quotes.toscrape.com/". 
It launches a browser, navigates to the website, and extracts quotes and their authors. 
The script continues to navigate through the pages until there are no more pages left. 
Finally, it closes the browser after scraping is done.'''


import asyncio
from playwright.async_api import async_playwright
import pandas as pd   


# Define an asynchronous function to perform the scraping
async def scraping():
    # Scrape quotes from the website
    async with async_playwright() as p:

        # Launch the browser in non-headless mode
        browser = await p.chromium.launch(headless=False)

        # Create a new page and Navigate to the quotes website
        page = await browser.new_page()
        await page.goto("https://quotes.toscrape.com/")
        content = await page.content()

        # Create a list to store the quotes and authors
        quotes_list = []

        # Loop through the pages and extract quotes until there are no more pages
        while True:
            # Select all quote elements on the current page
            quotes = await page.query_selector_all(".quote")
            
            # Extract quotes and authors from the current page
            for quote in quotes:
                text_element = await quote.query_selector(".text")
                author_element = await quote.query_selector(".author")
                quotes_list.append(({ "Quote": await text_element.inner_text(), "Author": await author_element.inner_text()}))
            
            # Check if there is a "Next" button to go to the next page
            next_button = await page.query_selector(".next a")
            if next_button:
                await next_button.click()
                # Wait for the next page to load before continuing
                await page.wait_for_load_state("networkidle")
            else:
                break
        # Close the browser after scraping is done
        await browser.close()
        return quotes_list

# Define a function to save the scraped quotes to a CSV file
def save_to_csv(quotes_list):
   # Converst data into dataframe and save it as a csv file
    df = pd.DataFrame(quotes_list)
    df.to_csv("quotes.csv", index=False)
         

if __name__ == "__main__":   
    # Run the scraping function and store the quotes in a variable
    quotes_list=asyncio.run(scraping())
    # Save the scraped quotes to a CSV file
    save_to_csv(quotes_list)