import certifi,sys,asyncio
certifi.where=lambda:"/root/.ccr/ca-bundle.crt"
import edge_tts
L={"w1":"إنت! أيوه إنت! بتفكر إنك أذكى مني؟",
"w2":"أضخم حيوان بدون عمود فقري، مين هو؟ جاوب بالتعليقات قبل ما يخلص الوقت!",
"w3":"الوقت خلص! الجواب: الحبار العملاق! كم واحد قال الأخطبوط؟ هاهاها!",
"w4":"حمّل من الوحش الحين، على آيفون وأندرويد."}
async def main():
    for k,t in L.items():
        await edge_tts.Communicate(t,"ar-JO-TaimNeural",pitch="-12Hz",rate="+5%").save(k+".mp3")
asyncio.run(main())
