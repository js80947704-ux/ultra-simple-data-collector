#!/usr/bin/env python3
"""
超简化数据收集器 - 最小可行产品
仅实现最核心的20%功能，满足80%需求
"""

import json
import sqlite3
import os
from datetime import datetime
from urllib.request import urlopen
from urllib.error import URLError

class UltraSimpleDataCollector:
    """超简化数据收集器 - 零依赖版本"""
    
    def __init__(self, config_file="simple_config.json"):
        self.config_file = config_file
        self.config = self.load_config()
        self.db_file = self.config.get("db_file", "simple_data.db")
        self.setup_database()
    
    def load_config(self):
        """加载配置 - 极简版本"""
        default_config = {
            "sources": [
                {"type": "url", "url": "https://news.baidu.com", "name": "百度新闻"},
                {"type": "url", "url": "https://github.com/trending", "name": "GitHub趋势"}
            ],
            "check_interval": 3600,
            "max_items": 20
        }
        
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                    # 简单合并，不处理复杂嵌套
                    for key in user_config:
                        if key in default_config:
                            default_config[key] = user_config[key]
            except:
                print(f"配置文件读取失败，使用默认配置")
        else:
            # 创建默认配置文件
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(default_config, f, indent=2, ensure_ascii=False)
        
        return default_config
    
    def setup_database(self):
        """设置数据库 - 最简单的表结构"""
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source TEXT,
                title TEXT,
                url TEXT,
                content TEXT,
                collected_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
        print(f"数据库初始化完成: {self.db_file}")
    
    def fetch_url_content(self, url, timeout=10):
        """获取URL内容 - 使用标准库，零依赖"""
        try:
            with urlopen(url, timeout=timeout) as response:
                content = response.read().decode('utf-8', errors='ignore')
                return content[:5000]  # 只取前5000字符
        except URLError as e:
            print(f"URL访问失败 {url}: {e}")
            return ""
        except Exception as e:
            print(f"获取内容失败 {url}: {e}")
            return ""
    
    def extract_simple_info(self, content, source_name):
        """提取简单信息 - 极简版本"""
        items = []
        
        # 超简单的信息提取逻辑
        lines = content.split('\n')
        for i, line in enumerate(lines[:self.config["max_items"]]):
            line = line.strip()
            if len(line) > 20 and len(line) < 200:  # 简单过滤
                item = {
                    "source": source_name,
                    "title": line[:100],
                    "url": "",  # 简化版本不提取URL
                    "content": line[:500],
                    "collected_time": datetime.now().isoformat()
                }
                items.append(item)
        
        return items
    
    def collect_from_source(self, source):
        """从单个源收集数据"""
        source_type = source.get("type", "url")
        source_url = source.get("url", "")
        source_name = source.get("name", "未知源")
        
        if not source_url:
            return []
        
        print(f"正在收集: {source_name} ({source_url})")
        
        if source_type == "url":
            content = self.fetch_url_content(source_url)
            if content:
                items = self.extract_simple_info(content, source_name)
                print(f"  收集到 {len(items)} 条数据")
                return items
        
        return []
    
    def save_items(self, items):
        """保存数据到数据库"""
        if not items:
            return 0
        
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        saved = 0
        for item in items:
            try:
                # 简单去重：基于标题
                cursor.execute(
                    "SELECT id FROM data WHERE title = ? AND source = ?",
                    (item["title"], item["source"])
                )
                if not cursor.fetchone():
                    cursor.execute(
                        "INSERT INTO data (source, title, url, content, collected_time) VALUES (?, ?, ?, ?, ?)",
                        (item["source"], item["title"], item["url"], item["content"], item["collected_time"])
                    )
                    saved += 1
            except Exception as e:
                print(f"保存数据失败: {e}")
        
        conn.commit()
        conn.close()
        
        if saved > 0:
            print(f"保存了 {saved} 条新数据")
        
        return saved
    
    def export_to_file(self, format="txt", filename=None):
        """导出数据到文件 - 极简版本"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"data_export_{timestamp}.{format}"
        
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        try:
            cursor.execute("SELECT source, title, content, collected_time FROM data ORDER BY collected_time DESC LIMIT 100")
            rows = cursor.fetchall()
            
            if format == "txt":
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(f"数据导出时间: {datetime.now()}\n")
                    f.write(f"总记录数: {len(rows)}\n")
                    f.write("="*50 + "\n\n")
                    
                    for row in rows:
                        source, title, content, time = row
                        f.write(f"来源: {source}\n")
                        f.write(f"标题: {title}\n")
                        f.write(f"时间: {time}\n")
                        f.write(f"内容: {content[:200]}...\n")
                        f.write("-"*30 + "\n")
            
            elif format == "json":
                data = []
                for row in rows:
                    source, title, content, time = row
                    data.append({
                        "source": source,
                        "title": title,
                        "content": content,
                        "time": time
                    })
                
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
            
            print(f"数据导出完成: {filename} ({len(rows)} 条记录)")
            
        except Exception as e:
            print(f"导出失败: {e}")
        finally:
            conn.close()
    
    def run_once(self):
        """运行一次收集任务"""
        print("="*50)
        print(f"开始数据收集任务 - {datetime.now()}")
        print("="*50)
        
        all_items = []
        
        for source in self.config.get("sources", []):
            items = self.collect_from_source(source)
            all_items.extend(items)
            # 简单延迟，避免请求过快
            import time
            time.sleep(1)
        
        saved_count = self.save_items(all_items)
        
        print("="*50)
        print(f"任务完成，共处理 {len(all_items)} 条数据，保存 {saved_count} 条新数据")
        print("="*50)
        
        return saved_count
    
    def show_stats(self):
        """显示简单统计信息"""
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM data")
        total = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(DISTINCT source) FROM data")
        sources = cursor.fetchone()[0]
        
        cursor.execute("SELECT MAX(collected_time) FROM data")
        latest = cursor.fetchone()[0]
        
        conn.close()
        
        print("\n" + "="*50)
        print("数据统计:")
        print(f"  总数据量: {total} 条")
        print(f"  数据源数量: {sources} 个")
        print(f"  最新收集时间: {latest}")
        print("="*50)

def main():
    """主函数 - 最简单的使用方式"""
    print("超简化数据收集器 v1.0")
    print("使用方法:")
    print("  1. 直接运行: python data_collector_simple.py")
    print("  2. 查看统计: python data_collector_simple.py stats")
    print("  3. 导出数据: python data_collector_simple.py export")
    print()
    
    import sys
    
    collector = UltraSimpleDataCollector()
    
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        if command == "stats":
            collector.show_stats()
        elif command == "export":
            collector.export_to_file("txt")
        elif command == "run":
            collector.run_once()
        else:
            print(f"未知命令: {command}")
    else:
        # 默认运行一次收集
        collector.run_once()
        collector.show_stats()

if __name__ == "__main__":
    main()