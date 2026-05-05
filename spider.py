import requests
from bs4 import BeautifulSoup
import json

def crawl_douban_movies():
    # 1. 伪装成浏览器（很重要！如果不加这个，豆瓣会发现你是爬虫并拒绝访问）
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    
    # 豆瓣 Top250 第一页的网址
    url = 'https://movie.douban.com/top250'
    
    print("开始爬取豆瓣电影数据，请稍候...\n")
    
    # 2. 发送请求，获取网页源代码
    response = requests.get(url, headers=headers)
    
    # 检查是否成功访问
    if response.status_code != 200:
        print(f"爬取失败！错误码: {response.status_code}")
        return

    # 3. 解析网页内容 (使用 BeautifulSoup)
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # 找到所有包含电影信息的区块 (class_='item')
    movie_items = soup.find_all('div', class_='item')
    
    movies_data = []
    
    # 4. 提取每一部电影的具体信息
    for item in movie_items:
        # 提取电影名
        title = item.find('span', class_='title').text
        
        # 提取评分
        rating = item.find('span', class_='rating_num').text
        
        # 提取相关信息区块 (包含导演、年份、类型等)
        bd = item.find('div', class_='bd').p.text.strip().split('\n')
        
        # bd[0] 包含导演和主演信息
        director_and_actors = bd[0].strip()
        
        # bd[1] 包含年份、国家、类型
        year_and_genre = bd[1].strip()
        
        # 组装成字典
        movie_info = {
            "title": title,
            "rating": rating,
            "details": director_and_actors,
            "tags": year_and_genre
        }
        movies_data.append(movie_info)
        
        print(f"成功抓取: 《{title}》 | 评分: {rating}")
        
    print("\n--- 爬取完成！共抓取了 25 部电影 ---")
    
    # （可选）把爬到的数据保存成一个 JSON 文件，这就是你项目的“本地数据库”了
    with open('crawled_movies.json', 'w', encoding='utf-8') as f:
        json.dump(movies_data, f, ensure_ascii=False, indent=4)
        print("数据已保存到当前目录下的 'crawled_movies.json' 文件中。")

if __name__ == '__main__':
    crawl_douban_movies()
   