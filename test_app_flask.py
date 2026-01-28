import pytest
import os
os.environ['TEST_DATABASE'] = 'databaseTest.db'
from app_flask import app
import database as db
from unittest.mock import patch, Mock
from aioresponses import aioresponses
import aiohttp
from aiohttp import ClientError
import scraper
import time

@pytest.fixture
def client():
    app.config['TESTING'] = True
    if os.path.exists('databaseTest.db'):
        try:
            os.remove('databaseTest.db')
        except PermissionError:
            pass 
    
    db.create_table()
    
    with app.test_client() as client:
        yield client
    
    # Cleanup after test
    time.sleep(0.2) 
    db.close_connections()
    
    import gc
    gc.collect()
    
    time.sleep(0.1)
    
    
    if os.path.exists('databaseTest.db'):
        try:
            os.remove('databaseTest.db')
        except PermissionError:
            pass  
#=========================================================
def test_greetings(client):
    headers = {'X-API-Key' : 'abc123'}
    response = client.get('/req', headers= headers)
    assert response.json['message']=='Welcome'
#+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=
#=========================================================
def test_fetch_single_valid_info(client):
    headers = {'X-API-Key' : 'abc123'}
    with patch('app_flask.for_flask_fetch_specific_page') as mock_fetch_single:
        mock_fetch_single.return_value = [{'url':'test','title':'test','content':'test'}]
        response= client.post('req/page/1', headers = headers)
        assert response.json[0]['url'] == 'test'
        assert response.status_code == 200
#=========================================================
def test_fetch_single_invalid_info(client):
    headers = {'X-API-Key' : 'abc123'}
    with patch('app_flask.for_flask_fetch_specific_page') as mock_fetch_single:
        mock_fetch_single.return_value = None
        response= client.post('req/page/1', headers = headers)
        assert response.status_code == 404
        assert response.json['error'] == 'error in fetching data'
#=========================================================
def test_fetch_single_invalid_api(client):
    headers = {'X-API-Key' : 'XXX'}
    with patch('app_flask.for_flask_fetch_specific_page') as mock_fetch_single:
        mock_fetch_single.return_value = None
        response= client.post('req/page/1', headers = headers)
        assert response.status_code == 404
        assert response.json['error'] == 'your API_Key is wrong'
#=========================================================
def test_fetch_single_lack_of_api(client):
    headers = {'X-API-Key' : 'XXX'}
    with patch('app_flask.for_flask_fetch_specific_page') as mock_fetch_single:
        mock_fetch_single.return_value = None
        response= client.post('req/page/1')
        assert response.status_code == 401
        assert response.json['error'] == "API KEY is needed"
#=========================================================
#+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=
def test_fetch_pages_valid_info(client):
    headers = {'X-API-Key' : 'abc123'}
    with patch('app_flask.for_flask_fetch_page') as mock_fetch_pages:
        mock_fetch_pages.return_value = [[{'url':'test','title':'test','content':'test'}],[{'url':'test2','title':'test2','content':'test2'}]]
        # mock_database.return_value = None
        response= client.post('req/pages/1', headers = headers)
        assert response.json[0][0]['url'] == 'test'
        assert response.json[1][0]['url'] == 'test2'
        assert response.status_code == 200
#=========================================================
def test_fetch_pages_invalid_info(client):
    headers = {'X-API-Key' : 'abc123'}
    with patch('app_flask.for_flask_fetch_page') as mock_fetch_pages:
        mock_fetch_pages.return_value = None
        response= client.post('req/pages/1', headers = headers)
        assert response.status_code == 500
#=========================================================
def test_fetch_pages_invalid_api(client):
    headers = {'X-API-Key' : 'XXX'}
    with patch('app_flask.for_flask_fetch_page') as mock_fetch_single:
        mock_fetch_single.return_value = None
        response= client.post('req/page/1', headers = headers)
        assert response.status_code == 404
        assert response.json['error'] == 'your API_Key is wrong'
#=========================================================
def test_fetch_pages_lack_of_api(client):
    headers = {'X-API-Key' : 'XXX'}
    with patch('app_flask.for_flask_fetch_page') as mock_fetch_single:
        mock_fetch_single.return_value = None
        response= client.post('req/page/1')
        assert response.status_code == 401
        assert response.json['error'] == "API KEY is needed"
#=========================================================
def test_delete_database_successfully(client):
    headers = {'X-API-Key' : 'abc123'}
    with patch('app_flask.for_flask_fetch_specific_page') as mock:
        mock.return_value= [{'url':'test','title':'test','content':'test'}]
        response = client.post('/req/page/1',headers=headers)
        
    response= client.get('delete/all', headers= headers)
    assert response.status_code == 200
    assert 'Database was deleted successfully' in response.json['message']
#=========================================================
def test_delete_database_unsuccessfully(client):
    headers = {'X-API-Key' : 'abc123'}
    os.remove('databaseTest.db')
    response= client.get('/delete/all' , headers= headers)
    assert response.status_code == 404
    assert 'error in deleting database' in response.json['error']        
#=========================================================        
def test_show_all_successfully(client):
    headers = {'X-API-Key' : 'abc123'}
    with patch('app_flask.for_flask_fetch_specific_page') as mock:
        mock.return_value=[{'url':'test','title':'testtitle','content':'test'}]
        client.post('req/page/1',headers= headers)
        
        response= client.get('show_all',headers=headers)
        assert response.status_code == 200
        assert response.json[0]['id'] == 1
        assert response.json[0]['title'] == 'testtitle'
#=========================================================        
def test_show_all_unsuccessfully(client):
    headers = {'X-API-Key' : 'abc123'}
    with patch('app_flask.for_flask_fetch_specific_page') as mock:
        mock.return_value=[{'url':'test','title':'testtitle','content':'test'}]
        response= client.get('show_all',headers=headers)
        assert response.status_code == 201
        assert response.json['message'] == 'There is no data in database'
#=========================================================        
#+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=
#+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=
#+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=
#Test Scraper.py
#+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=
@pytest.mark.asyncio
async def test_fetch_single_url():
    with aioresponses() as mock:
        Fake_html='''
                    <div class="main-wrapper">
                        <ul class="newsList2">
                            <li>
                                <div class='col-md-8 col-sm-6 col-xs-8 SearchDesc'>
                                    <a href='www.testhref1.com>
                                        testtitle1
                                    </a>
                                </div>
                            </li>
                            <li>
                                <div class='col-md-8 col-sm-6 col-xs-8 SearchDesc'>
                                    <a href='www.testhref2.com>
                                        testtitle2
                                    </a>
                                </div>
                            </li>
                        </ul>
                    </div>
                    '''
        mock.get('www.test.com',body= Fake_html,status= 200)             
        async with aiohttp.ClientSession() as session:
            response=await scraper.fetch_single_url('www.test.com', session)
        assert response == Fake_html
#=========================================================
@pytest.mark.asyncio
async def test_fetch_single_url_retry_test():
    with aioresponses() as mock:
        mock.get('www.test.com', exception = ClientError())
        mock.get('www.test.com', exception = ClientError())
        mock.get('www.test.com', exception = ClientError())
        async with aiohttp.ClientSession() as session:
            response = await scraper.fetch_single_url('www.test.com', session)
        assert response == None
# =========================================================
@pytest.mark.asyncio
async def test_fetch_single_url_retry_test2():
    before= time.time()
    with aioresponses() as mock:
        Fake_html='''
                    <div class="main-wrapper">
                        <ul class="newsList2">
                            <li>
                                <div class='col-md-8 col-sm-6 col-xs-8 SearchDesc'>
                                    <a href='www.testhref1.com>
                                        testtitle1
                                    </a>
                                </div>
                            </li>
                            <li>
                                <div class='col-md-8 col-sm-6 col-xs-8 SearchDesc'>
                                    <a href='www.testhref2.com>
                                        testtitle2
                                    </a>
                                </div>
                            </li>
                        </ul>
                    </div>
                    '''
        mock.get('www.test.com', exception = ClientError())
        mock.get('www.test.com', exception = ClientError())
        mock.get('www.test.com', body= Fake_html, status= 200)
        async with aiohttp.ClientSession() as session:
            response = await scraper.fetch_single_url('www.test.com', session)
    after= time.time()    
    assert response == Fake_html
    assert after-before >= 3
#=========================================================
@pytest.mark.asyncio
async def test_parse_page():
    
        Fake_html='''
                <div class="main-wrapper">
                    <ul class="newsList2">
                        <li>
                            <div class='col-md-8 col-sm-6 col-xs-8 SearchDesc'>
                                <a href='www.testhref1.com'>
                                    testtitle1
                                </a>
                            </div>
                        </li>
                        <li>
                            <div class='col-md-8 col-sm-6 col-xs-8 SearchDesc'>
                                <a href='www.testhref2.com'>
                                    testtitle2
                                </a>
                            </div>
                        </li>
                    </ul>
                </div>
                '''
        with patch('scraper.fetch_single_url') as mocktestpatch, patch('scraper.news_content') as mock_news_content:
            mocktestpatch.return_value= Fake_html
            mock_news_content.return_value= 'Contents'
            async with aiohttp.ClientSession() as session:
                response= await scraper.parse_page('www.test.com', session)
        
        assert response[0]['title']  == 'testtitle1'
        assert response[0]['url'] == 'www.testhref1.com'
        assert response[1]['title'] == 'testtitle2'
#=========================================================
@pytest.mark.asyncio
async def test_news_content():
    Fake_html='''
            <div class="main-wrapper">
                <article>
                    <p>
                        contents are here1
                    </p>
                    <p>
                        contents are here2
                    </p>
                </article>
            </div>
            '''
    with aioresponses() as mock:
        mock.get('www.testcontents.com', body= Fake_html, status= 200)
        async with aiohttp.ClientSession() as session:
            response= await scraper.news_content('www.testcontents.com' , session)
        assert response.strip() == 'contents are here1contents are here2'
#=========================================================
