import json
import os
import time


class AgriSci11BankBuilder:
    """Shared Grade 11 Agricultural Sciences parametric question bank builder (300/500/200)."""

    def __init__(self, filename, prefix, topic_name, paper):
        self.filename = filename
        self.prefix = prefix
        self.topic_name = topic_name
        self.paper = paper
        self.t0 = time.time()
        self.targets = {"easy": 300, "medium": 500, "hard": 200}
        self.diff_counts = {"easy": 0, "medium": 0, "hard": 0}
        self.seen_texts = set()
        self.questions = []

    def done(self, diff):
        return self.diff_counts[diff] >= self.targets[diff]

    def add_q(self, diff, subtopic, q_text, correct, wrongs, explanation, cognitive=None, diagram=None):
        diff = diff.lower()
        if self.diff_counts[diff] >= self.targets[diff]:
            return False
        q_clean = q_text.strip()
        if q_clean in self.seen_texts:
            return False
        corr = str(correct).strip()
        clean_wrongs = []
        w_seen = set()
        for w in wrongs:
            ws = str(w).strip()
            if ws and ws != corr and ws not in w_seen:
                w_seen.add(ws)
                clean_wrongs.append(ws)
        if len(clean_wrongs) < 6:
            return False

        self.seen_texts.add(q_clean)
        self.diff_counts[diff] += 1
        cog = cognitive or ("Knowledge" if diff == "easy" else ("Application" if diff == "medium" else "Analysis"))
        q_obj = {
            "id": f"{self.prefix}_{len(self.questions) + 1:04d}",
            "topic": self.topic_name,
            "subtopic": subtopic,
            "paper": self.paper,
            "difficulty": diff,
            "question": q_clean,
            "correct_answer": corr,
            "wrong_answers_pool": clean_wrongs[:8],
            "explanation": explanation.strip(),
            "tags": {
                "grade": "11",
                "subject": "Agricultural Sciences",
                "paper": self.paper,
                "topic": self.topic_name,
                "subtopic": subtopic,
                "cognitive_level": cog,
                "difficulty": diff,
            },
        }
        if diagram is not None:
            q_obj["diagram"] = diagram
        self.questions.append(q_obj)
        return True

    def save(self):
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        fpath = os.path.join(base_dir, self.filename)
        assert self.diff_counts == self.targets, f"Target mismatch for {self.filename}: {self.diff_counts} vs {self.targets}"
        with open(fpath, "w", encoding="utf-8") as f:
            json.dump(self.questions, f, indent=2, ensure_ascii=False)
        elapsed = time.time() - self.t0
        print(
            f"Generated {len(self.questions)} Qs for Grade 11 Agri Sciences: "
            f"{self.topic_name} ({self.diff_counts}) -> {self.filename} in {elapsed:.2f}s"
        )
        return fpath
