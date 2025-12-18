#!/usr/bin/env python3
# -*- coding:utf-8 -*-

import re

class FinalSheiAnalyzer:
    def __init__(self):
        self.INTERROGATIVE = "疑問 (Interrogative): Who"
        self.EXISTENTIAL = "存在 (Existential): Someone"
        self.UNIVERSAL = "全稱 (Universal): Anyone/Whoever"

        self.VERBS = ["吃", "做", "買", "喜歡", "看"]

        # 強疑問許可者 (優先級最高)
        self.INTERROGATIVE_VERBS = ["想知道", "問", "打聽", "好奇"]
        self.QUESTION_PARTICLES = ["呢"]

        # 全稱前綴詞 (Universal Prefixes)
        # wulun/bulun 可以許可 shei 的全稱解讀
        # 這些詞通常出現在 '誰' 之前
        self.UNIVERSAL_PREFIXES = ["無論", "不論", "不管"]

    def analyze(self, sentence):
        print(f"分析句子: 「{sentence}」")

        if "誰" not in sentence:
            return "錯誤：句子中沒有包含 '誰'。"

        # --- 規則 0: 強疑問許可者 (Hierarchy: Int > Univ) ---
        for v in self.INTERROGATIVE_VERBS:
            if v in sentence:
                return self._result(self.INTERROGATIVE, f"偵測到強疑問動詞 '{v}'。")

        if any(sentence.endswith(p) or sentence.endswith(p + "？") for p in self.QUESTION_PARTICLES):
            return self._result(self.INTERROGATIVE, f"偵測到句尾疑問詞 '呢'。")

        # --- 規則 1: 檢查「無論/不論」 ---
        #   wulun/bulun can license universal reading.
        for prefix in self.UNIVERSAL_PREFIXES:
            if prefix in sentence:
                reason = f"偵測到無條件句引導詞 '{prefix}' (wulun/bulun)。這許可了 '誰' 的全稱解讀。"
                return self._result(self.UNIVERSAL, reason)

        # --- 規則 A: 結構檢查 ---
        if "什麼" in sentence and "都" in sentence:
            idx_shei = sentence.find("誰")
            idx_shenme = sentence.find("什麼")
            idx_dou = sentence.find("都")
            # 確保順序是 誰...什麼...都
            if -1 < idx_shei < idx_shenme < idx_dou:
                verb_found = False
                for verb in self.VERBS:
                    if verb in sentence[idx_shei:idx_shenme]:
                        verb_found = True
                        break

                if not verb_found:
                    return self._result(self.INTERROGATIVE,
                                        "偵測到無動詞分隔，'什麼' 阻斷了 '誰'。")
                else:
                    return self._result(self.UNIVERSAL, "偵測到子句主語結構：'都' 量化整個子句。")

        # --- 規則 2: 左向條件 (The Leftness Condition) ---
        if re.search(r"誰.*?(都|也)", sentence):
            return self._result(self.UNIVERSAL, "符合左向條件：'誰' 在 '都/也' 左側。")

        # --- 規則 3: 存在讀法 (Non-veridical) ---
        if "嗎" in sentence:
            return self._result(self.EXISTENTIAL, "是非問句，偵測到句尾疑問詞 '呢' ")

        if any(k in sentence for k in ["如果", "要是", "若"]):
            return self._result(self.EXISTENTIAL, "非確指語境 (條件句)。")

        if "沒" in sentence or "不" in sentence:
            if (sentence.find("沒") != -1 and sentence.find("沒") < sentence.find("誰")) or \
                    (sentence.find("不") != -1 and sentence.find("不") < sentence.find("誰")):
                return self._result(self.EXISTENTIAL, "非確指語境 (否定詞在前)。")
        # --- 規則 4: 預設疑問 ---
        return self._result(self.INTERROGATIVE, "預設為疑問詞。")

    def _result(self, reading, reason):
        print(f"  ➜ 判讀結果: {reading}")
        print(f"  ➜ 依據: {reason}\n")
        return reading


# ==========================================
# 新增測試案例
# ==========================================
analyzer = FinalSheiAnalyzer()

# 疑問 (因為 '想知道' > '都')
analyzer.analyze("我想知道誰都不吃牛肉")

# 全稱 (因為有 '都')
analyzer.analyze("這裡誰都不吃牛肉")

# 疑問 (因為 '呢' > '以為')
analyzer.analyze("他以為誰喜歡什麼呢")

# 存在 (Existential): Someone
analyzer.analyze("他們都是什麼很重要的誰嗎")

analyzer.analyze("你都不理誰")

analyzer.analyze("你誰都不理")

# 疑問 (Interrogative): Who
analyzer.analyze("誰什麼都吃呢")

# 疑問(Interrogative): Who
analyzer.analyze("你有看到誰？")

# 存在 (Existential): Someone
analyzer.analyze("你沒看到誰？")

# 全稱 (Universal): Anyone/Whoever
analyzer.analyze("誰吃什麼都跟我無關")

# 全稱 (Universal): Anyone/Whoever
analyzer.analyze("無論誰吃什麼，我都不在乎")

# Question:
analyzer.analyze("誰都吃什麼？")