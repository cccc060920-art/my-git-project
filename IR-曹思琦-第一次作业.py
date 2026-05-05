import os
import re

class SimpleIRSystem:
    def __init__(self):
        # 倒排索引核心结构
        self.dictionary = {}  # key: term, value: [df, postings]
        self.doc_map = {}     # docID -> 文件名映射
        self.doc_count = 0    

    # ---------------------- 1. 读取并预处理 TXT ----------------------
    def read_txt(self, folder_path):
        """读取文件夹下所有 .txt 文件"""
        for filename in os.listdir(folder_path):
            if filename.endswith(".txt"):
                self.doc_count += 1
                doc_id = self.doc_count
                self.doc_map[doc_id] = filename

                # 读取文件内容
                with open(os.path.join(folder_path, filename), "r", encoding="utf-8") as f:
                    text = f.read()

                # 预处理：分词 + 小写 + 去符号
                tokens = self.preprocess(text)
                # 构建 <term, docID> 对
                self.add_tokens_to_index(tokens, doc_id)

        print(f"✅ 读取完成！共载入 {self.doc_count} 个 TXT 文件")
        print("文档映射:", self.doc_map)

    def preprocess(self, text):
        """文本预处理：转小写、去标点、分词"""
        text = text.lower()
        # 只保留字母和数字
        text = re.sub(r"[^\w\s]", "", text)
        # 按空格分词
        return text.split()

    # ---------------------- 2. 构建倒排索引 ----------------------
    def add_tokens_to_index(self, tokens, doc_id):
        """把分词结果加入倒排索引"""
        # 一篇文档只记录一次
        unique_terms = set(tokens)

        for term in unique_terms:
            if term not in self.dictionary:
                self.dictionary[term] = [0, []]  # [df, postings]

            df, postings = self.dictionary[term]
            # 保证 docID 不重复、有序
            if doc_id not in postings:
                postings.append(doc_id)
                postings.sort()
                self.dictionary[term][0] = len(postings)

    # ---------------------- 3. 查询功能 ----------------------
    def query(self, query_str):
        """
        支持：
        - 单个词：information
        - 多个词：information retrieval（默认 AND）
        """
        query_terms = self.preprocess(query_str)
        if not query_terms:
            print("🔍 查询词不能为空")
            return

        print(f"\n🔍 查询: {query_str}")
        print(f"分词结果: {query_terms}")

        # 检查所有词是否存在
        for t in query_terms:
            if t not in self.dictionary:
                print(f"❌ 词典中不存在词: {t}")
                return

        # 取出所有倒排表
        posting_lists = [self.dictionary[t][1] for t in query_terms]

        # 多个词 = 求交集（AND）
        result = self.intersect(posting_lists)

        if not result:
            print("📂 没有匹配的文档")
            return

        # 输出结果
        print("✅ 匹配文档 ID:", result)
        print("📄 匹配文件名:")
        for doc_id in result:
            print(f"  - {self.doc_map[doc_id]}")

    def intersect(self, posting_lists):
        """倒排表求交集（双指针算法）"""
        if not posting_lists:
            return []
        # 按长度从小到大（查询优化）
        posting_lists.sort(key=len)
        result = posting_lists[0]

        for plist in posting_lists[1:]:
            result = self.merge_two(result, plist)
            if not result:
                break
        return result

    def merge_two(self, p1, p2):
        """合并两个有序倒排表求交集"""
        i = j = 0
        res = []
        while i < len(p1) and j < len(p2):
            if p1[i] == p2[j]:
                res.append(p1[i])
                i += 1
                j += 1
            elif p1[i] < p2[j]:
                i += 1
            else:
                j += 1
        return res

# ---------------------- 测试运行 ----------------------
if __name__ == "__main__":

    # 1. 创建 IR 系统
    ir = SimpleIRSystem()

    # 2. 读取当前目录下 txt_files 文件夹里的所有 TXT
    current_dir = os.path.dirname(os.path.abspath(__file__)) #获取当前脚本所在目录
    txt_folder_path = os.path.join(current_dir, "txt_files")
    ir.read_txt(txt_folder_path)

    # 3. 开始查询
    ir.query("information")        # 单个词
    ir.query("information retrieval") # 多个词（AND）

    ir.query("BLCU") 