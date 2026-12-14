import asyncio, json, os, edge_tts
VOICES = {
 "旁白":("zh-CN-YunxiNeural","+0Hz","+0%"), "讲解员":("zh-CN-YunhaoNeural","+5Hz","+3%"),
 "寒":("zh-CN-YunxiaNeural","+10Hz","+5%"), "黄精":("zh-CN-YunyangNeural","-8Hz","-8%"),
 "土鸡":("zh-CN-YunjianNeural","-5Hz","+0%"), "党参":("zh-CN-YunfengNeural","+0Hz","-3%"),
 "生姜":("zh-CN-XiaoyiNeural","+8Hz","+5%"), "红枣":("zh-CN-XiaohanNeural","+5Hz","+0%"),
 "敏姐":("zh-CN-XiaoxiaoNeural","+0Hz","+2%"), "老爷子":("zh-CN-YunzeNeural","-10Hz","-10%"),
 "记者":("zh-CN-XiaoruiNeural","+3Hz","+3%"),
}
async def one(sh):
    out = f"tts/{sh['video']}-{sh['shot']:02d}.mp3"
    pass  # force regen
    text = sh['line'].replace('（脚步声，风雪声）','').replace('（推门声）','')
    if not text.strip() or set(text) <= set('…。 '): print(out,'skip'); return
    v,p,r = VOICES.get(sh['speaker'],("zh-CN-YunxiNeural","+0Hz","+0%"))
    c = edge_tts.Communicate(text, v, pitch=p, rate=r)
    await c.save(out)
    print(out)
async def main():
    os.makedirs('tts', exist_ok=True)
    manifest = json.load(open('manifest.json', encoding='utf-8'))
    for sh in manifest: await one(sh)
asyncio.run(main())
