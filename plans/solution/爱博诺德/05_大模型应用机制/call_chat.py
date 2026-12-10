import os
import time
from openai import OpenAI


client = OpenAI(
    api_key=os.environ["LLM_API_KEY"],
    base_url=os.environ["LLM_BASS_URL"],
    timeout=60.0,
)

short_question = "Say hello."

note = (
    "本段文字只用于增加输入长度，与上面的问题没有关系。"
    "仓库货架按通道、层和格位编号，纸质单据按日期装入档案盒。"
    "盒脊写上年、月和流水号，盒内目录只列标题和页数，不写业务结论。"
    "室温保持在常温范围，避免阳光直射和潮湿。"
    "搬运时平放，不叠放超过规定层数。"
    "到期档案按清单移交，移交单留存联与盒号一一对应。"
)
long_questioin = short_question + "\n\n" + note * 14

def send_messages(question):
    started = time.perf_counter()
    response = client.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=[
            {"role": "system", "content": "只回答一个词「库存」或「其他」"},
            {"role": "user", "content": question}
        ],
        max_tokens=32,
        temperature=1,
        stream=False,
        extra_body={"thinking": {"type": "disabled"}},
    )
    elapsed_seconds = time.perf_counter() - started
    return response.model_dump_json(indent=2), elapsed_seconds


def main():
    for _ in range(3):
        print(send_messages("用一句话解释库存")[0])


if __name__ == "__main__":
    main()
