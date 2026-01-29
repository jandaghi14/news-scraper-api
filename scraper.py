from bs4 import BeautifulSoup
import aiohttp
import asyncio


async def fetch_single_url(main_url, session, max_attempt=3):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    for attempt in range(max_attempt):
        try:
            async with session.get(main_url,headers = headers) as response:
                if response.status != 200:
                    raise aiohttp.ClientError(f'Bad status code:{response.status}') 
                data = await response.text()
                return data
        except Exception as e:
            if attempt == max_attempt-1:
                print(f'After {max_attempt} times, fetching failed')
                return None
            wait = 2 ** attempt
            print(f'It was the {attempt+1} attemp. After waiting {wait} seconds, fetching will be repeated!')
            await asyncio.sleep(wait)
        
async def news_content(url, session):
    content=''
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    async with session.get(url,headers=headers) as response:
        if response.status != 200:
                    raise aiohttp.ClientError(f'Bad status code:{response.status}') 
        data = await response.text()
        soup= BeautifulSoup(data, 'lxml')
        main_wrapper= soup.find('div' ,class_='main-wrapper')
        article= main_wrapper.find('article')
        ps= article.find_all('p')
        for p in ps:
            content+=p.text.strip()
        return content

async def parse_page(main_url, session):   
    newses_list=[]     
    html = await fetch_single_url(main_url, session)
    soup= BeautifulSoup(html, 'lxml')
    main_wrapper = soup.find('div' , class_='main-wrapper')
    if not main_wrapper:
        print(f"No main-wrapper found at {main_url}")
        return []
    ul = main_wrapper.find('ul' , class_='newsList2')        
    newses = ul.find_all('li')
    for news in newses:
        title = news.find('div' , class_='col-md-8 col-sm-6 col-xs-8 SearchDesc').find('a').text.strip()
        url = news.find('div' , class_='col-md-8 col-sm-6 col-xs-8 SearchDesc').find('a')['href']
        content = await news_content(url,session)
        newses_list.append({'title': title,
                            'url' : url,
                            'content' : content})

    
    return newses_list
        
#===========================================================        
async def fetch_specific_page(main_url,page_number):
    if page_number!=1:
        main_url = main_url+f'?page={page_number}'
    async with aiohttp.ClientSession() as sesson:
        result = await parse_page(main_url,sesson)
    return result
        
def for_flask_fetch_specific_page(main_url,page_number): 
    result = asyncio.run(fetch_specific_page(main_url,page_number))
    return result
#===========================================================        
async def fetch_urls(main_url, number_of_pages=1):
    url_list=[]
    async with aiohttp.ClientSession() as session:
        for page in range(number_of_pages):
            if page != 0:
                url= main_url+f"?page={page+1}"
            if page == 0:    
                url = main_url
            url_list.append(parse_page(url,session))
        result= await asyncio.gather(*url_list)
    return result

def for_flask_fetch_page(main_url,page_number): 
    result = asyncio.run(fetch_urls(main_url,page_number))
    return result
            
#===========================================================        
    
if __name__=='__main__':
    main_url = 'https://www.tala.ir/news/76'
    for_flask_fetch_specific_page(main_url,1)

