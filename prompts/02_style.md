# 02 · 编曲风格提示词（MiniMax Music · 海螺音乐）

**用在哪一步**：[WORKFLOW.md](../WORKFLOW.md) 第 1 步的后半段。
**交给谁**：先用通用大语言模型把风格拆成五栏，再把拼好的英文提示词和第 1 步的歌词一起交给 MiniMax Music（海螺音乐）生成歌曲。
**产出**：`data/style.txt` 和歌曲音频（例如 `song.mp3`，不放进仓库）。

---

## 《拾光谣》实录：`data/style.txt`

```text
Chinese guofeng pop ballad in Mandarin, 74 BPM, 4/4, D major, warm, nostalgic, tender.
Female lead, solo mezzo-soprano, sings every line, clear Mandarin diction. Verses: close-miked, breathy, gentle. Chorus: opens up warm and full, holds the last word of each line. Bridge: quiet, raw, exposed. Final chorus: soaring, gentle vibrato; soft female harmony only on lines in parentheses.
Guzheng plays the intro alone, then answers vocal phrases, never over the voice. Dizi flute plays a short solo after the first chorus. Soft piano carries the chords throughout. Strings enter at the pre-chorus and swell in each chorus. Light hand percussion from verse 2; gentle full drums only in choruses.
Bridge: piano and strings only. Key change up a whole step into the final chorus, the loudest point. Vocal in front of the mix, short warm reverb. Ends on solo guzheng under the last held vocal note, then silence.
```

## 拆成五栏看

| 栏目 | 《拾光谣》写了什么 | 为什么这样写 |
| --- | --- | --- |
| **BPM** | `74 BPM, 4/4` | 慢速抒情。74 BPM 时一拍约 0.81 秒，逐字时间轴里一个字的间隔多在 0.3–0.4 秒，镜头里的摇椅、走路节奏都按这个速度设计 |
| **调性** | `D major`；`Key change up a whole step into the final chorus` | 大调保证温暖；最后一段副歌升一个全音，对应画面里「重逢」的情绪高点 |
| **人声** | `Female lead, solo mezzo-soprano` / 主歌 `breathy` / 副歌 `holds the last word` / 只有括号里的句子加和声 | 明确独唱，避免模型自作主张加男声；括号和声与歌词里的 `(在我身旁)` 一一对应 |
| **乐器进出** | 古筝前奏独奏、之后只在人声空隙应答；第一段副歌后笛子短独奏；钢琴贯穿；弦乐从预副歌进入；手鼓从第二段主歌进入；架子鼓只在副歌 | 每件乐器写清楚「什么时候进、什么时候不出声」，比堆形容词更管用 |
| **段落结构** | Bridge 只留钢琴和弦乐；最后一段副歌最响；结尾古筝托住最后一个长音后静音 | 与歌词里的方括号段落一一对应，生成的歌曲段落边界更清楚，逐字对齐也更稳 |

开头一句 `Chinese guofeng pop ballad in Mandarin ... warm, nostalgic, tender.` 是总述，写曲风、语言和情绪，不属于五栏中的任何一栏。

---

## 提示词模板（复制后填空）

先把下面这段交给通用大语言模型，让它产出英文风格提示词：

```text
请帮我写一段给 AI 作曲工具用的英文风格提示词，四段、每段一两句，总长不超过 1000 个英文字符。
歌词已经写好，段落标记如下：________（粘贴第 1 步歌词里的全部 [段落] 行）

请按五栏组织，每栏都要具体到「哪一段、哪件乐器、进还是出」：
1. BPM：____ BPM，____ 拍（例：74 BPM, 4/4）
2. 调性：____（例：D major；最后一段副歌升一个全音）
3. 人声：____（性别、声部、独唱还是合唱；主歌 / 副歌 / Bridge 各自的唱法；和声只出现在括号句）
4. 乐器进出：____（每件乐器第一次出现在哪一段，哪些段落它不出声）
5. 段落结构：____（哪一段最安静，哪一段最响，结尾怎么收）

第一句写总述：曲风 + 语言 + 三个情绪词。
不要出现任何歌手或乐队的名字，不要写「像某某歌曲」。
```

拿到结果后：

1. 存成 `data/style.txt`（你自己的项目里放在对应位置）。
2. 在 MiniMax Music（海螺音乐）里填入这段风格提示词，并粘贴第 1 步带方括号段落标记的完整歌词。
3. 多生成几版，挑人声咬字最清楚的一版。咬字越清楚，第 2 步的逐字对齐越准。

## 验收

- 五栏都有，且每栏都落到具体段落或乐器上。
- 风格提示词里的段落名与歌词里的方括号标记一致。
- 选定的音频从头听到尾，每一句歌词都唱到了，没有漏句或多出的即兴段落。
