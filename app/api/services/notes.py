"""
笔记模块
负责笔记的存储、检索、管理
"""

import json
import uuid

import numpy as np
import os
from datetime import datetime

from pycparser.ply.yacc import resultlimit


#
# from sklearn.feature_extraction.text import TfidfVectorizer
# from sklearn.metrics.pairwise import cosine_similarity

class Notes:
    """笔记类
    1. 初始化笔记存储路径，加载已有笔记
    2. 添加笔记
        2.1 自动生成笔记ID
        2.2 存储笔记内容、标题、标签、创建时间、更新时间
        2.3 保存笔记到文件
    3. 搜索笔记
        3.1 根据ID获取笔记
    4. 更新笔记
     4.1 根据ID更新笔记内容、标题、标签、更新时间
    5. 删除笔记
        5.1 根据ID删除笔记
    6. 列出笔记
        6.1 支持分页查询
    """
    def __init__(self, storage_path: str ="notes") -> None:
        self.storage_path = storage_path

        if not os.path.exists(self.storage_path):
            os.makedirs(self.storage_path)

        self.note_path = os.path.join(self.storage_path, "notes.json")

        if not os.path.exists(self.note_path):
            with open(self.note_path, "w", encoding="utf-8") as f:
                json.dump([], f, ensure_ascii=False, indent=2)
                pass

        else :
            if(os.path.getsize(self.note_path) == 0):
                with open(self.note_path, "w", encoding="utf-8") as f:
                    json.dump([], f, ensure_ascii=False, indent=2)

        op = self.load_note()

    def load_note(self):
        self.notes = []
        if os.path.exists(self.note_path):
            with open(self.note_path, "r", encoding="utf-8") as f:
                data = json.loads(f.read())
                i = 1
                for note in data:
                    data[i-1]['id'] = i
                    i += 1
                self.notes = data
            with (open(self.note_path, "w", encoding="utf-8")) as f:
                f.write(json.dumps(self.notes, ensure_ascii=False, indent=4))
        return self.notes


    def _add_note(self, note_1: dict) :
        note = note_1.copy()
        note['id'] = len(self.notes)+1
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        note['created_at'] = now  # 转换为ISO格式字符串
        note['updated_at'] = now
        self.notes.append(note)
        with (open(self.note_path, "w", encoding="utf-8")) as f:
            f.write(json.dumps(self.notes, ensure_ascii=False,indent=2))

    def _get_note(self, note_id: int) -> dict:
        for note in self.notes:
            if note['id'] == note_id:
                return note

    def _rewrite_note(self, note_id: int,new_note: dict) -> dict:
        note_id = int (note_id)
        i = 1
        for note in self.notes:
            if note['id'] == note_id:
                no = note.copy()
                no['updated_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                no['title'] = new_note['title']
                no['content'] = new_note['content']
                self.notes[i - 1] = no
                with (open(self.note_path, "w", encoding="utf-8")) as f:
                    f.write(json.dumps(self.notes, ensure_ascii=False, indent=4))
                return True
            i += 1
        return False

    def _clear(self):
        with (open(self.note_path, "w", encoding="utf-8")) as f:
            self.notes = []
            f.write(json.dumps([], ensure_ascii=False, indent=4))

    def _delete_note(self, note_id: int) -> dict:
        note_id = int(note_id)
        for note in self.notes:
            if note['id'] == note_id:
                self.notes.remove(note)
                with (open(self.note_path, "w", encoding="utf-8")) as f:
                    f.write(json.dumps(self.notes, ensure_ascii=False, indent=4))
                return True
        return False

    def list_notes(self) -> list:
        self.load_note()
        return list(self.notes)

    def _search_note(self, text: str) -> dict:
        result = []
        for note in self.notes:
            if text in note['title'] or text in note['content']:
                result.append(note)
                continue
            for tag in note['tags']:
                if text in tag:
                    result.append(note)
                    break
        return result