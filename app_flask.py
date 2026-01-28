from flask import Flask, jsonify,request
from database import save_to_database, get_all,delete_all_database
from scraper import for_flask_fetch_specific_page,for_flask_fetch_page
from database import create_table
create_table()

def require_auth(func):
    def wrapper(*args, **kwargs):
        VALID_API_KEYS = ["abc123" , "xyz789"]
        api_key = request.headers.get('X-API-Key')
        if not api_key:
            return jsonify({"error" : "API KEY is needed"}), 401
        if api_key not in VALID_API_KEYS:
            return jsonify({"error" : "your API_Key is wrong" }) , 404
        return func(*args,**kwargs)
    wrapper.__name__ = func.__name__
    return wrapper   
#================================================================================================
app = Flask(__name__)
@app.route('/req')
def greetings():
    return jsonify({'message':'Welcome'}), 200
#================================================================================================
@app.route('/req/page/<int:page_number>', methods=['POST'])
@require_auth
def fetch_single(page_number):
    main_url = 'https://www.tala.ir/news/76'
    data = for_flask_fetch_specific_page(main_url, page_number)
    
    if not data:
        return jsonify({'error': 'error in fetching data'}), 404
    
    result = save_to_database([data])
    if result:
        return jsonify(data), 200
    return jsonify({'error': 'error in saving in database'}), 404
#================================================================================================
@app.route('/req/pages/<int:page_number>',methods = ['POST'])
@require_auth
def fetch_pages(page_number):
    main_url = 'https://www.tala.ir/news/76'
    data= for_flask_fetch_page(main_url,page_number)
    result = save_to_database(data)
    if result:
        return jsonify(data) , 200
    return jsonify({'error':'error in saving in database'}) , 500
#================================================================================================
@app.route('/show_all')
@require_auth
def show_all():
    all_newses=[]
    data= get_all()
    for news in data:
        all_newses.append({
            'id' : news[0],
            'title' : news[2],
            'url': news[1],
            'timestamp' : news[3],
            'content' : news[4]
        })
    if all_newses:
        return jsonify(all_newses) , 200
    return jsonify({'message' : 'There is no data in database'}) , 201
#================================================================================================
@app.route('/delete/all')
@require_auth
def delete_all_db():
    result= delete_all_database()
    if result != True:
        return jsonify({'error':f'error in deleting database:{result}'}) , 404
    if result == True:
        return jsonify({'message' : 'Database was deleted successfully'}) , 200
    
#================================================================================================

    
    



if __name__=="__main__":
    app.run(debug=True)