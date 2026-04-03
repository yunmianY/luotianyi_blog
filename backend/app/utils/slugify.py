import re
import unicodedata

def slugify(text: str) -> str:
    """
    将标题转换为 URL 友好的 slug
    例如: "Hello World!" -> "hello-world"
    """
    # 标准化为 NFKD 形式（分解带音调字符）
    text = unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode('ascii')
    # 转为小写
    text = text.lower()
    # 移除标点符号，只保留字母、数字、空格、连字符
    text = re.sub(r'[^a-z0-9\s-]', '', text)
    # 将空格和连续连字符替换为单个连字符
    text = re.sub(r'[-\s]+', '-', text)
    # 去除首尾连字符
    text = text.strip('-')
    return text