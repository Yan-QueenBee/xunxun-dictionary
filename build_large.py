#!/usr/bin/env python3
"""
批量抓取 3500 常用汉字数据 (via zdic.net)
输出 dict-large.json 用于 GitHub Pages 在线查询
"""
import json, re, time, urllib.request, urllib.parse, sys

OUTPUT = "dict-large.json"

# 现代汉语常用字表 3500 字（简化版，去重）
CHARS = """
的一是在不了有和人这中大为上个国我以要他时来用们生到作地于出就分对成会可主发年动同工也能下过子说产种面而方后多定行学法所民得经十三之进着等部度家电力里如水化高自二理起小物现实加量都两体制机当使点从业本去把性好应开它合还因由其些然前外天政四日那社义事平形相全表间样与关各重新线内数正心反你明看原又么利比或但质气第向道命此变条只没结解问意建月公无系军很情最者代立已通并提直题党程展五果料象员革位入常文总次品式活设及管特件长求老头基资边流路级少图山统接知较将组见计别她手角期根论运农指几九区强放决西被干做必战先回则任取据处队南给色光门即保治北造百规热领七海口东导器压志世金增争济阶油思术极交受联什认六共权收证改清己美再采转更单风切打白教速花带安场身车例真务具万每目至达走积示议声报斗完类八离华名确才科张信马节话米整空元况今集温传土许步群广石记需段研界拉林律叫且究观越织装影算低持音众书布复容儿须际商非验连断深难近矿千周委素技备半办青省列习响约支般史感劳便团往酸历市克何除消构府称太准精值号率族维划选标写存候毛亲快效斯院查江型眼王按格养易置派层片始却专状育厂京识适属圆包火住调满县局照参红细引听该铁价严首底液官德随病苏失尔死讲配女黄推显谈罪神艺呢席含企望密批营项防举球英氧势告李台落木帮轮破亚师围注远字材排供河态封另施减树溶怎止案言士均武固叶鱼波视仅费紧爱左章早朝害续轻服试食充兵源判护司足某练差致板田降黑犯负击范继兴似余坚曲输修故城夫够送笔船占右财吃富春职觉汉画功巴跟虽杂飞检吸助升阳互初创抗考投坏策古径换未跑留钢曾端责站简述钱副尽帝射草冲承独令限阿宣环双请超微让控州良轴找否纪益依优顶础载倒房突坐粉敌略客袁冷胜绝析块剂测丝协诉念陈仍罗盐友洋错苦夜刑移频逐靠混母短皮终聚汽村云哪既距卫停烈央察烧迅境若印洲刻括激孔搞甚室待核校散侵吧甲游久菜味旧模湖货损预阻毫普稳乙妈植息扩银语挥酒守拿序纸医缺雨吗针刘啊急唱误训愿审附获茶鲜粮斤孩脱硫肥善龙演父渐血欢械掌歌沙著刚攻谓盾讨晚粒乱燃矛乎杀药宁鲁贵钟煤读班伯香介迫句丰培握兰担弦蛋沉假穿执答乐谁顺烟缩征脸喜松脚困异免背星福买染井概慢怕磁倍祖皇促静补评翻肉践尼衣宽扬棉希伤操垂秋宜氢套督振架亮末宪庆编牛触映雷销诗座居抓裂胞呼娘景威绿晶厚盟衡鸡孙延危胶屋乡临陆顾掉呀灯岁措束耐剧玉赵跳哥季课凯胡额款绍卷齐伟蒸殖勇苗川炉岩弱零杨奏沿露杆探滑镇饭浓航怀赶库夺伊灵税途灭赛归召鼓播盘裁险康唯录菌纯借糖盖横符私努堂域枪润幅哈竟
""".replace('\n','').replace(' ','').replace('竟','')

def main():
    chars = []
    seen = set()
    for c in CHARS:
        if c not in seen and '一' <= c <= '鿿':
            seen.add(c)
            chars.append(c)

    print(f"准备抓取 {len(chars)} 个汉字…")

    results = []
    ok = fail = 0
    t0 = time.time()

    for i, char in enumerate(chars):
        try:
            encoded = urllib.parse.quote(char)
            url = f"https://www.zdic.net/hans/{encoded}"
            req = urllib.request.Request(url, headers={
                "User-Agent": "Mozilla/5.0 (compatible; XunxunDict/1.0)",
            })
            with urllib.request.urlopen(req, timeout=8) as resp:
                html = resp.read().decode("utf-8", errors="replace")

            entry = {"char": char}

            # pinyin
            m = re.search(r'class="jbjs-reading__py"[^>]*>([^<]+)', html)
            if m: entry["pinyin"] = m.group(1).strip()

            # radical, strokes
            rows = re.findall(r'<div class="meta-row"[^>]*>(.*?)</div>', html, re.DOTALL)
            for row in rows:
                pairs = re.findall(
                    r'class="meta-badge"[^>]*>\s*([^<]+)\s*</span>\s*'
                    r'<(?:span|a)[^>]*class="meta-(?:value|pinyin|radical|zhuyin)[^"]*"[^>]*>\s*([^<]*)',
                    row
                )
                for badge, val in pairs:
                    badge = badge.strip(); val = val.strip()
                    if not val: continue
                    if badge in ("拼音","注音") and "pinyin" not in entry:
                        entry["pinyin"] = val
                    elif badge == "部首": entry["radical"] = val
                    elif badge == "总笔画":
                        try: entry["strokes"] = int(val)
                        except ValueError: pass

            # meaning (first 2 definitions)
            defs = re.findall(r'class="jbjs-item__def"[^>]*>([^<]+)', html)
            if defs: entry["meaning"] = "；".join(d.strip() for d in defs[:2] if d.strip())

            if entry.get("pinyin") or entry.get("meaning"):
                results.append(entry)
                ok += 1
            else:
                fail += 1

            sys.stdout.write(f"\r  [{i+1}/{len(chars)}] {char} ✓{ok} ✗{fail}")
            sys.stdout.flush()
            time.sleep(0.25)  # polite rate limiting

        except Exception as e:
            fail += 1
            sys.stdout.write(f"\r  [{i+1}/{len(chars)}] {char} ✗{fail} (err)")
            sys.stdout.flush()
            time.sleep(0.5)

    elapsed = time.time() - t0
    print(f"\n\n完成！{ok} 成功, {fail} 失败, 耗时 {elapsed:.0f}s")

    with open(OUTPUT, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    size_kb = len(json.dumps(results, ensure_ascii=False)) / 1024
    print(f"保存 {len(results)} 条到 {OUTPUT} ({size_kb:.0f} KB)")

if __name__ == "__main__":
    main()
