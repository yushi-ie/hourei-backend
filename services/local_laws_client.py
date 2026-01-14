import json
import os
import xml.etree.ElementTree as ET
import re

# Adjusted path to look for law_index.json in ../data/ relative to this file
INDEX_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "law_index.json")

class LocalLawsClient:
    """ローカルのXMLファイルを使用するクライアント"""
    
    _index = None
    
    @classmethod
    def _load_index(cls):
        if cls._index is None:
            if os.path.exists(INDEX_FILE):
                with open(INDEX_FILE, "r", encoding="utf-8") as f:
                    cls._index = json.load(f)
            else:
                cls._index = []
        return cls._index

    @classmethod
    def search(cls, keyword: str, limit: int = 10, offset: int = 0):
        index = cls._load_index()
        
        # Simple substring search
        # keyword can be space-separated
        keywords = keyword.split()
        
        matches = []
        for item in index:
            title = item["law_title"]
            # Check if all keywords are in title
            if all(k in title for k in keywords):
                matches.append(item)
                
        # Pagination
        total = len(matches)
        
        sliced_matches = matches[offset : offset + limit]
        
        items = []
        for m in sliced_matches:
            items.append({
                "law_info": {
                    "law_id": m["law_id"],
                    "law_num": m["law_num"],
                },
                "revision_info": {
                    "law_title": m["law_title"]
                },
                "sentences": [
                    {
                        "position": 1,
                        "text": m["law_title"], # Just show title
                    }
                ]
            })

        return {
            "total_count": total,
            "sentence_count": len(items), # In this mock, 1 "sentence" per law
            "items": items,
            "next_offset": offset + limit if offset + limit < total else 0
        }

    @classmethod
    def get_law_detail(cls, law_id: str):
        index = cls._load_index()
        item = next((i for i in index if i["law_id"] == law_id), None)
        
        if not item:
            return {"error": "not_found"}
        
        xml_path = item["xml_path"]
        # Fix path if it is relative to original project
        # Ideally we don't depend on absolute paths from the other project.
        # But if the XMLs are scattered, we might have issues.
        # For now, let's assume xml_path is absolute or we can find it.
        # If xml_path is in laws-api-ai-mcp-tool/backend/xml/... we might need to adjust.
        
        if not os.path.isabs(xml_path):
             # Try to resolve relative to the original location if possible
             # Or assume it was copied? 
             # We didn't copy XMLs yet. 
             pass

        if not os.path.exists(xml_path):
             return {"error": "file_not_found"}
             
        try:
            tree = ET.parse(xml_path)
            root = tree.getroot()
            json_structure = cls._xml_to_dict(root)
            
            return {
                "law_info": {
                    "law_id": item["law_id"],
                    "law_num": item["law_num"],
                },
                "revision_info": {
                    "law_title": item["law_title"]
                },
                "law_full_text": json_structure,
                "attached_files_info": []
            }
            
        except Exception as e:
            return {"error": str(e)}

    @staticmethod
    def _xml_to_dict(elem):
        d = {"tag": elem.tag}
        if elem.attrib:
            d["attr"] = elem.attrib
        
        children_list = []
        
        # ElementTree .text is text before first child
        if elem.text and elem.text.strip():
            children_list.append(elem.text)
            
        for child in elem:
            children_list.append(LocalLawsClient._xml_to_dict(child))
            # .tail is text after this child
            if child.tail and child.tail.strip():
                children_list.append(child.tail)
        
        if children_list:
            d["children"] = children_list
            
        return d
