import re
import unicodedata
import hashlib

def slugify(text: str) -> str:
    """
    将标题转换为 URL 友好的 slug
    支持中文字符，例如: "洛天依" -> "luo-tian-yi" 或使用哈希值
    """
    # 首先尝试将中文转换为拼音（如果没有拼音库，则使用哈希值）
    # 由于没有拼音库，我们使用更简单的方案：
    # 1. 检查是否包含中文字符
    has_chinese = any('\u4e00' <= char <= '\u9fff' for char in text)
    
    if has_chinese:
        # 对于中文，使用标题的 MD5 哈希值的前 8 位作为 slug
        # 这样可以保证 URL 友好且唯一
        hash_obj = hashlib.md5(text.encode('utf-8'))
        return hash_obj.hexdigest()[:8]
    
    # 对于非中文，使用原有的 slugify 逻辑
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