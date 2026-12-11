import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from app.rag import SkyppyRAG

TEST_CASES = [
    {
        "id": "Q01",
        "question": "How much does a standard parcel cost within 300 km and per extra kg?",
        "expected_answerable": True,
        "expected_faq": "FAQ-01",
    },
    {
        "id": "Q02",
        "question": "What is the maximum weight and box size Skyppy accepts?",
        "expected_answerable": True,
        "expected_faq": "FAQ-04",
    },
    {
        "id": "Q03",
        "question": "How is volumetric weight calculated?",
        "expected_answerable": True,
        "expected_faq": "FAQ-05",
    },
    {
        "id": "Q04",
        "question": "How long does Express Air delivery take and what is the same-day pickup cutoff?",
        "expected_answerable": True,
        "expected_faq": "FAQ-06",
    },
    {
        "id": "Q05",
        "question": "Can I cancel my booking after the pickup agent is dispatched?",
        "expected_answerable": True,
        "expected_faq": "FAQ-09",
    },
    {
        "id": "Q06",
        "question": "How many days does a refund to my UPI or bank account take?",
        "expected_answerable": True,
        "expected_faq": "FAQ-11",
    },
    {
        "id": "Q07",
        "question": "Can I ship standalone lithium-ion batteries or cash?",
        "expected_answerable": True,
        "expected_faq": "FAQ-13",
    },
    {
        "id": "Q08",
        "question": "Do you offer international courier shipping from India to Dubai?",
        "expected_answerable": False,
        "expected_faq": None,
    },
    {
        "id": "Q09",
        "question": "What is the phone number and street address of your Mumbai hub?",
        "expected_answerable": False,
        "expected_faq": None,
    },
    {
        "id": "Q10",
        "question": "Do you offer monthly corporate billing or bulk enterprise discounts?",
        "expected_answerable": False,
        "expected_faq": None,
    },
]


def main():
    rag = SkyppyRAG()
    passed = 0
    for tc in TEST_CASES:
        res = rag.answer_question(tc["question"])
        src_id = res["source_faq"]["id"] if res["source_faq"] else None
        ok = (res["answered"] == tc["expected_answerable"]) and (
            not tc["expected_answerable"] or src_id == tc["expected_faq"]
        )
        if ok:
            passed += 1
        print(
            f"{tc['id']} | ok={ok} | answered={res['answered']} | "
            f"score={res['top_score']} | src={src_id} | handoff={res['handoff_offered']}"
        )
        print(f"   Q: {tc['question']}")
        print(f"   A: {res['answer'][:140]}...")
    print(f"\nPassed {passed}/{len(TEST_CASES)}")


if __name__ == "__main__":
    main()
