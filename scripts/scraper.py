"""
DeeploveNotes 社交媒体数据爬虫
爬取 X / TikTok / Reddit 三平台的公开数据
"""

import json
import time
import os
from datetime import datetime
from pathlib import Path

try:
    import requests
except ImportError:
    print("请先安装 requests: pip install requests")
    exit(1)

USERNAME = "DeeploveNotes"
OUTPUT_DIR = Path(__file__).parent / "data"
OUTPUT_DIR.mkdir(exist_ok=True)

HEADERS = {
    "User-Agent": "DeeploveNotes-Dashboard/1.0 (personal analytics tool)"
}

BROWSER_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}


def scrape_reddit():
    """爬取 Reddit 用户公开数据（无需 API Key）"""
    print(f"[Reddit] 正在爬取 u/{USERNAME} ...")

    base_url = f"https://www.reddit.com/user/{USERNAME}"
    result = {
        "platform": "Reddit",
        "username": USERNAME,
        "scraped_at": datetime.now().isoformat(),
        "profile": {},
        "posts": []
    }

    # 获取用户信息
    try:
        about_url = f"{base_url}/about.json"
        resp = requests.get(about_url, headers=HEADERS, timeout=15)
        if resp.status_code == 200:
            data = resp.json().get("data", {})
            result["profile"] = {
                "karma_post": data.get("link_karma", 0),
                "karma_comment": data.get("comment_karma", 0),
                "karma_total": data.get("total_karma", 0),
                "created_utc": data.get("created_utc"),
                "subscribers": data.get("subreddit", {}).get("subscribers", 0),
            }
            print(f"  [OK] 总 Karma: {result['profile'].get('karma_total', 'N/A')}")
        else:
            print(f"  [FAIL] 获取用户信息失败: HTTP {resp.status_code}")
    except Exception as e:
        print(f"  [FAIL] 获取用户信息异常: {e}")

    # 获取帖子列表
    time.sleep(2)
    try:
        posts_url = f"{base_url}/submitted.json?limit=50&sort=new"
        resp = requests.get(posts_url, headers=HEADERS, timeout=15)
        if resp.status_code == 200:
            children = resp.json().get("data", {}).get("children", [])
            for child in children:
                post = child.get("data", {})
                result["posts"].append({
                    "title": post.get("title", ""),
                    "subreddit": post.get("subreddit", ""),
                    "score": post.get("score", 0),
                    "upvote_ratio": post.get("upvote_ratio", 0),
                    "num_comments": post.get("num_comments", 0),
                    "created_utc": post.get("created_utc"),
                    "url": f"https://reddit.com{post.get('permalink', '')}",
                    "is_video": post.get("is_video", False),
                })
            print(f"  [OK] 获取 {len(result['posts'])} 条帖子")
        else:
            print(f"  [FAIL] 获取帖子失败: HTTP {resp.status_code}")
    except Exception as e:
        print(f"  [FAIL] 获取帖子异常: {e}")

    return result


def scrape_x():
    """
    尝试爬取 X/Twitter 公开数据
    注意: 没有 API Key 的情况下，X 的反爬非常严格
    这里使用公开可访问的方式尝试获取基本信息
    """
    print(f"[X/Twitter] 正在尝试爬取 @{USERNAME} ...")

    result = {
        "platform": "X",
        "username": USERNAME,
        "scraped_at": datetime.now().isoformat(),
        "profile": {},
        "posts": [],
        "note": "X 无 API Key 时公开数据极为有限，建议手动补充"
    }

    # 尝试通过 syndication API 获取部分数据
    try:
        # Twitter syndication timeline (有时可用)
        url = f"https://syndication.twitter.com/srv/timeline-profile/screen-name/{USERNAME}"
        resp = requests.get(url, headers=BROWSER_HEADERS, timeout=15)
        if resp.status_code == 200 and resp.text:
            # 简单提取一些基本信息
            import re
            # 尝试提取推文文本
            tweets = re.findall(r'"full_text":"(.*?)"', resp.text)
            likes = re.findall(r'"favorite_count":(\d+)', resp.text)
            retweets = re.findall(r'"retweet_count":(\d+)', resp.text)

            for i, tweet in enumerate(tweets[:20]):
                result["posts"].append({
                    "text": tweet[:100],
                    "likes": int(likes[i]) if i < len(likes) else 0,
                    "retweets": int(retweets[i]) if i < len(retweets) else 0,
                })
            if result["posts"]:
                print(f"  [OK] 获取 {len(result['posts'])} 条推文")
            else:
                print("  [!] 未获取到推文数据，可能需要手动录入")
        else:
            print(f"  [!] Syndication API 不可用 (HTTP {resp.status_code})，建议手动录入")
    except Exception as e:
        print(f"  [!] X 爬取失败: {e}，建议手动录入")

    return result


def scrape_tiktok():
    """
    尝试爬取 TikTok 公开数据
    TikTok 反爬严格，但部分公开接口可尝试
    """
    print(f"[TikTok] 正在尝试爬取 @{USERNAME} ...")

    result = {
        "platform": "TikTok",
        "username": USERNAME,
        "scraped_at": datetime.now().isoformat(),
        "profile": {},
        "posts": [],
        "note": "TikTok 反爬严格，数据可能不完整，建议手动补充"
    }

    try:
        # 尝试 TikTok 公开页面
        url = f"https://www.tiktok.com/@{USERNAME}"
        resp = requests.get(url, headers=BROWSER_HEADERS, timeout=15)

        if resp.status_code == 200:
            import re
            # 尝试从 SSR 数据中提取
            # TikTok 在页面中嵌入了 JSON 数据
            json_match = re.search(r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>', resp.text)
            if json_match:
                try:
                    page_data = json.loads(json_match.group(1))
                    user_detail = page_data.get("__DEFAULT_SCOPE__", {}).get("webapp.user-detail", {})
                    user_info = user_detail.get("userInfo", {})

                    stats = user_info.get("stats", {})
                    result["profile"] = {
                        "followers": stats.get("followerCount", 0),
                        "following": stats.get("followingCount", 0),
                        "likes": stats.get("heartCount", 0),
                        "videos": stats.get("videoCount", 0),
                    }
                    print(f"  [OK] 粉丝: {result['profile'].get('followers', 'N/A')}, 获赞: {result['profile'].get('likes', 'N/A')}")
                except (json.JSONDecodeError, KeyError) as e:
                    print(f"  [!] 解析 TikTok 数据失败: {e}")
            else:
                print("  [!] 未找到 TikTok 页面数据，可能被反爬拦截")
        else:
            print(f"  [!] TikTok 页面请求失败: HTTP {resp.status_code}")
    except Exception as e:
        print(f"  [!] TikTok 爬取失败: {e}")

    return result


def save_results(reddit_data, x_data, tiktok_data):
    """保存爬取结果"""
    all_data = {
        "scraped_at": datetime.now().isoformat(),
        "username": USERNAME,
        "platforms": {
            "reddit": reddit_data,
            "x": x_data,
            "tiktok": tiktok_data,
        }
    }

    output_file = OUTPUT_DIR / "latest.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(all_data, f, ensure_ascii=False, indent=2)

    # 保存历史记录
    history_file = OUTPUT_DIR / f"snapshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(history_file, "w", encoding="utf-8") as f:
        json.dump(all_data, f, ensure_ascii=False, indent=2)

    print(f"\n数据已保存到: {output_file}")
    return output_file


def main():
    print("=" * 50)
    print(f"  DeeploveNotes 社媒数据爬虫")
    print(f"  时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)
    print()

    reddit_data = scrape_reddit()
    time.sleep(2)
    x_data = scrape_x()
    time.sleep(2)
    tiktok_data = scrape_tiktok()

    output_file = save_results(reddit_data, x_data, tiktok_data)

    print("\n" + "=" * 50)
    print("  爬取完成！")
    print(f"  接下来运行 generate_dashboard.py 生成看板")
    print("=" * 50)

    return output_file


if __name__ == "__main__":
    main()
