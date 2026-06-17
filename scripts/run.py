"""
一键运行：爬取数据 + 生成看板
"""
from scraper import main as scrape
from generate_dashboard import main as generate

if __name__ == "__main__":
    scrape()
    print()
    generate()
    print("\n完成！用浏览器打开 dashboard.html 查看看板。")
