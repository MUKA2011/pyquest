"""Chapter 5 — 字符森林 · 字符串 (10 levels).

Authored as Python strings so Markdown and code blocks are easy to edit;
tools/build_content.py turns this into data/levels.json.
"""

from content._common import L, t

LEVELS = [
    L(
        5, 1,
        "字符的坐标",
        "用索引和 len() 找到字符串里的字符与长度",
        2,
        ["索引", "负索引", "len()"],
        lesson=r"""
        ## 从 0 开始的坐标

        字符串是一串字符，每个字符都有一个位置（索引），从左往右从 0 开始：

        ```python
        word = "planet"
        print(word[0])    # p
        print(word[2])    # a
        print(word[-1])   # t
        print(len(word))  # 6
        ```

        - 正索引从 0 开始：`word[0]` 是第一个字符。
        - 负索引从末尾数：`word[-1]` 是最后一个字符，`word[-2]` 是倒数第二个。
        - `len(word)` 返回字符个数。
        - 索引超出范围时会报 `IndexError`。
        """,
        task=r"""
        请读入一行**非空**文本（不含空格），输出三行：

        ```text
        第一个：<第一个字符>
        最后一个：<最后一个字符>
        长度：<字符个数>
        ```

        例如输入 `mango`，应输出：

        ```text
        第一个：m
        最后一个：o
        长度：5
        ```

        文本可能包含中文或英文字母；使用 `input()` 时不要加提示语。
        """,
        solution="""
        word = input()
        print(f"第一个：{word[0]}")
        print(f"最后一个：{word[-1]}")
        print(f"长度：{len(word)}")
        """,
        hints=[
            '字符串中的每个字符都有一个索引；想一想第一个、最后一个和总长度分别怎么取。',
            '用 `word[0]` 取第一个字符，用 `word[-1]` 取最后一个字符，用 `len(word)` 取长度；输出时用 f-string 加上中文标签。',
            '先写 `word = input()`；三行标签依次是 `第一个：`、`最后一个：`、`长度：`，注意中文冒号；`input()` 里不要写提示语。',
        ],
        tests=[
            t("英文单词", "第一个：f\n最后一个：t\n长度：6", input="forest\n"),
            t("单个字符", "第一个：a\n最后一个：a\n长度：1", input="a\n"),
            t("中文文本", "第一个：字\n最后一个：林\n长度：4", input="字符森林\n"),
        ],
        needs_input=True,
    ),
    L(
        5, 2,
        "切下一片叶子",
        "用切片取出字符串的片段、间隔字符和倒序",
        2,
        ["切片", "步长", "倒序"],
        lesson=r"""
        ## 切下一段字符串

        切片用 `[开始:结束]` 取出一段字符，**包含开始，不包含结束**：

        ```python
        word = "garden"
        print(word[0:3])   # gar
        print(word[2:])    # rden
        print(word[:4])    # gard
        ```

        切片还可以带第三个数字（步长）：

        ```python
        print(word[::2])   # gre
        print(word[::-1])  # nedrag
        ```

        - 开始或结束可以省略：`word[:3]` 从头取 3 个，`word[-3:]` 取最后 3 个。
        - 步长为 2 表示每隔一个取一个；步长为 `-1` 表示倒着取。
        - 切片的下标超出长度也不会报错，会自动截断到字符串边界。
        """,
        task=r"""
        请读入一行文本（不含空格，长度至少为 4），输出五行：

        ```text
        第2到第4个：<从索引 1 到索引 3 的字符>
        前三个：<前三个字符>
        后三个：<后三个字符>
        隔一个取一个：<从第一个字符开始，每次跳过一个>
        倒序：<倒着读>
        ```

        例如输入 `mango`，应输出：

        ```text
        第2到第4个：ang
        前三个：man
        后三个：ngo
        隔一个取一个：mno
        倒序：ognam
        ```

        提示：使用切片完成；不要给 `input()` 加提示语。
        """,
        solution="""
        text = input()
        print(f"第2到第4个：{text[1:4]}")
        print(f"前三个：{text[:3]}")
        print(f"后三个：{text[-3:]}")
        print(f"隔一个取一个：{text[::2]}")
        print(f"倒序：{text[::-1]}")
        """,
        hints=[
            '把“第 2 到第 4 个”翻译成切片：起点是索引 1，终点写到 4（但不包含 4）。',
            '用 `text[1:4]`、`text[:3]`、`text[-3:]`、`text[::2]`、`text[::-1]` 分别得到五个结果；输出时用 f-string 加上标签。',
            '五行顺序不要变；标签里的冒号是中文冒号；`text[::2]` 从第一个字符开始隔一个取一个，`text[::-1]` 才是倒序。',
        ],
        tests=[
            t("forest 的切片", "第2到第4个：ore\n前三个：for\n后三个：est\n隔一个取一个：frs\n倒序：tserof", input="forest\n"),
            t("长度正好为 4", "第2到第4个：bcd\n前三个：abc\n后三个：bcd\n隔一个取一个：ac\n倒序：dcba", input="abcd\n"),
            t("中文文本", "第2到第4个：符森林\n前三个：字符森\n后三个：符森林\n隔一个取一个：字森\n倒序：林森符字", input="字符森林\n"),
        ],
        needs_input=True,
    ),
    L(
        5, 3,
        "寻词启事",
        "用 count() 和 find() 统计子串并定位",
        2,
        ["count()", "find()", "子串"],
        lesson=r"""
        ## 数一数，再找一找

        `count(子串)` 返回子串出现的次数，`find(子串)` 返回第一次出现的索引；找不到时 `find()` 返回 `-1`：

        ```python
        phrase = "watermelon"
        print(phrase.count("melon"))   # 1
        print(phrase.find("melon"))    # 5
        print(phrase.find("pear"))     # -1
        ```

        - 子串出现多次时，`find()` 只给出第一次的位置。
        - `count()` 统计不重叠的出现，并且区分大小写。
        - 位置索引从 0 开始。
        """,
        task=r"""
        请读入两行：

        1. 第一行是一段文本（可以包含空格）。
        2. 第二行是要查找的子串（非空）。

        输出两行：

        ```text
        出现次数：<子串出现的次数>
        首次位置：<第一次出现的索引，找不到时为 -1>
        ```

        索引从 0 开始，区分大小写。例如输入：

        ```text
        campfire stories
        fire
        ```

        应输出：

        ```text
        出现次数：1
        首次位置：4
        ```

        不要给 `input()` 加提示语。
        """,
        solution="""
        text = input()
        part = input()
        print(f"出现次数：{text.count(part)}")
        print(f"首次位置：{text.find(part)}")
        """,
        hints=[
            '用字符串的 `count()` 数出现次数，用 `find()` 找第一次出现的位置。',
            '读入两行后，分别写 `text.count(part)` 和 `text.find(part)`；输出时把这两个表达式放进 f-string。',
            '先输出“出现次数：”再输出“首次位置：”；找不到时 `find()` 会自动返回 -1，不需要自己判断；`input()` 不要加提示语。',
        ],
        tests=[
            t("banana 中的 an", "出现次数：2\n首次位置：1", input="banana\nan\n"),
            t("mississippi 中的 issi 重叠", "出现次数：1\n首次位置：1", input="mississippi\nissi\n"),
            t("aaaa 中的 aa 不重叠", "出现次数：2\n首次位置：0", input="aaaa\naa\n"),
            t("找不到的子串", "出现次数：0\n首次位置：-1", input="abc\nz\n"),
        ],
        needs_input=True,
    ),
    L(
        5, 4,
        "大小写变装",
        "用 upper()、lower() 和 title() 转换大小写",
        2,
        ["upper()", "lower()", "title()"],
        lesson=r"""
        ## 变大写、变小写、变标题

        字符串提供了几个大小写转换方法：

        ```python
        caption = "Morning Breeze"
        print(caption.upper())        # MORNING BREEZE
        print(caption.lower())        # morning breeze
        print("spring wind".title())  # Spring Wind
        ```

        - `upper()` 全部转大写，`lower()` 全部转小写，`title()` 让每个单词首字母大写、其余字母小写。
        - 这些方法**返回新字符串**，不会修改原字符串。
        - 它们只对英文字母生效，中文字符不受影响。
        """,
        task=r"""
        请读入一行英文句子（可以包含空格和大小写字母），依次输出三行：

        1. 全部大写
        2. 全部小写
        3. 每个单词首字母大写、其余字母小写

        不要输出标签。例如输入 `quiet river`，应输出：

        ```text
        QUIET RIVER
        quiet river
        Quiet River
        ```

        只输出转换后的三行；不要给 `input()` 加提示语。
        """,
        solution="""
        sentence = input()
        print(sentence.upper())
        print(sentence.lower())
        print(sentence.title())
        """,
        hints=[
            '三个转换分别对应字符串的 `upper()`、`lower()` 和 `title()` 方法。',
            '先用 `sentence = input()` 读入整行，再把三个方法的结果分别 `print()` 出来。',
            '输出顺序是大写、小写、标题式；每行只放转换结果，不要加标签；`input()` 不要加提示语。',
        ],
        tests=[
            t("小写句子", "QUIET RIVER\nquiet river\nQuiet River", input="quiet river\n"),
            t("已是大写", "HELLO WORLD\nhello world\nHello World", input="HELLO WORLD\n"),
            t("单个字母", "A\na\nA", input="a\n"),
            t("大小写混合", "HELLO WORLD\nhello world\nHello World", input="heLLo WoRLD\n"),
        ],
        needs_input=True,
    ),
    L(
        5, 5,
        "清理输入边缘",
        "用 lstrip()、rstrip() 和 strip() 去掉首尾空白",
        2,
        ["strip()", "lstrip()", "rstrip()"],
        lesson=r"""
        ## 去掉首尾的空白

        `strip()` 去掉字符串首尾的空白，`lstrip()` 只去左边，`rstrip()` 只去右边：

        ```python
        raw = "  oak  "
        print("[" + raw.strip() + "]")    # [oak]
        print("[" + raw.lstrip() + "]")   # [oak  ]
        print("[" + raw.rstrip() + "]")   # [  oak]
        ```

        - 空白包括空格、制表符和换行符等；字符串**中间**的空白不会被去掉。
        - 这三个方法都返回新字符串，原字符串不变。
        - 需要让空格“看得见”时，可以自己加上方括号等标记再输出。
        """,
        task=r"""
        请读入一行文本（首尾可能带有空格，中间也可能有空格）。分别输出去掉左边空格、去掉右边空格、去掉两边空格后的结果。为了看清空格，请把每行结果放在英文方括号里输出。

        例如输入 `  pine  `（前后各两个空格），应输出：

        ```text
        [pine  ]
        [  pine]
        [pine]
        ```

        - 第一行只去左边空格，第二行只去右边空格，第三行去掉两边空格。
        - 中间的空格要保留。
        - 不要给 `input()` 加提示语。
        """,
        solution="""
        line = input()
        print("[" + line.lstrip() + "]")
        print("[" + line.rstrip() + "]")
        print("[" + line.strip() + "]")
        """,
        hints=[
            '分别用 `lstrip()`、`rstrip()`、`strip()` 去掉左边、右边、两边的空白。',
            '读入整行后，把每个结果用方括号夹起来再输出，例如 `"[" + line.lstrip() + "]"`。',
            '顺序是左边、右边、两边；方括号里要保留另一侧的空格；`input()` 不要加提示语。',
        ],
        tests=[
            t("pine 两侧有空格", "[pine  ]\n[  pine]\n[pine]", input="  pine  \n"),
            t("两侧都没有空格", "[forest]\n[forest]\n[forest]", input="forest\n"),
            t("整行都是空格", "[]\n[]\n[]", input="     \n"),
            t("中间有空格", "[two words  ]\n[  two words]\n[two words]", input="  two words  \n"),
        ],
        needs_input=True,
    ),
    L(
        5, 6,
        "词语替换站",
        "用 replace() 替换子串，并用 count() 统计替换次数",
        2,
        ["replace()", "count()"],
        lesson=r"""
        ## 把指定文字换掉

        `replace(旧, 新)` 会把字符串中**所有**旧子串替换成新子串，并返回新字符串：

        ```python
        note = "sun and rain"
        print(note.replace("rain", "wind"))   # sun and wind
        print(note)                           # sun and rain（原字符串没有改变）
        ```

        - 替换区分大小写，并且会处理所有匹配。
        - 想统计替换了多少处，可以在替换前用 `count(旧)`。
        - `replace()` 不会修改原字符串。
        """,
        task=r"""
        请读入三行：

        1. 原文本
        2. 旧子串（非空）
        3. 新子串

        把原文本中的所有旧子串替换成新子串，输出两行：

        ```text
        替换后：<替换后的文本>
        替换次数：<替换前旧子串出现的次数>
        ```

        例如输入：

        ```text
        the red fox
        red
        blue
        ```

        应输出：

        ```text
        替换后：the blue fox
        替换次数：1
        ```

        不要给 `input()` 加提示语。
        """,
        solution="""
        text = input()
        old = input()
        new = input()
        print(f"替换后：{text.replace(old, new)}")
        print(f"替换次数：{text.count(old)}")
        """,
        hints=[
            '用 `replace()` 得到替换后的文本；替换次数要用替换前的原文来数。',
            '读入三行后，分别写成 `text.replace(old, new)` 和 `text.count(old)`；注意 `count()` 要在替换前算，或者先存结果再替换。',
            '输出顺序是先“替换后”再“替换次数”；标签里面是中文冒号；`input()` 读三行时不要加提示语。',
        ],
        tests=[
            t("red 换成 blue", "替换后：the blue fox\n替换次数：1", input="the red fox\nred\nblue\n"),
            t("banana 中的 na", "替换后：baNANA\n替换次数：2", input="banana\nna\nNA\n"),
            t("找不到旧子串", "替换后：no match\n替换次数：0", input="no match\ncat\ndog\n"),
            t("多个 a", "替换后：x-b-x\n替换次数：2", input="a-b-a\na\nx\n"),
        ],
        needs_input=True,
    ),
    L(
        5, 7,
        "拆开再拼好",
        "用 split() 拆分句子，再用 join() 重新连接",
        2,
        ["split()", "join()"],
        lesson=r"""
        ## 拆成单词，再拼回句子

        `split()` 按空白把字符串拆成若干段，返回一个**列表**（第 6 章会系统学习列表；这里先把它当成一组分段）：

        ```python
        sentence = "north south east"
        parts = sentence.split()
        print(parts)          # ['north', 'south', 'east']
        print(len(parts))     # 3
        ```

        `join()` 把若干段字符串用指定连接符拼起来：

        ```python
        print(" / ".join(parts))   # north / south / east
        ```

        - 不带参数的 `split()` 会按任意多的空白拆分，并自动忽略首尾空白。
        - `join()` 的写法是 `分隔符.join(列表)`，分隔符在前，列表在后。
        """,
        task=r"""
        请读入一行英文句子：单词之间可能有一个或多个空格，行首和行尾也可能有多余空格。请按空白拆成单词，然后输出三行：

        ```text
        单词数：<单词个数>
        逗号连接：<用英文逗号连接所有单词>
        短横线连接：<用英文短横线连接所有单词>
        ```

        例如输入 `  red   green blue  `（前后和中间有多余空格），应输出：

        ```text
        单词数：3
        逗号连接：red,green,blue
        短横线连接：red-green-blue
        ```

        不要给 `input()` 加提示语。
        """,
        solution="""
        words = input().split()
        print(f"单词数：{len(words)}")
        print("逗号连接：" + ",".join(words))
        print("短横线连接：" + "-".join(words))
        """,
        hints=[
            '不带参数的 `split()` 会自动按任意空白拆分，并忽略首尾空白；`join()` 用来把单词用指定符号连起来。',
            '先写 `words = input().split()`；单词数是 `len(words)`，两种连接分别是 `",".join(words)` 和 `"-".join(words)`。',
            '输出顺序是单词数、逗号连接、短横线连接；标签后面的冒号是中文冒号；`join()` 的分隔符要写在点号前面。',
        ],
        tests=[
            t("多余空格", "单词数：3\n逗号连接：red,green,blue\n短横线连接：red-green-blue", input="  red   green blue  \n"),
            t("单个单词", "单词数：1\n逗号连接：apple\n短横线连接：apple", input="apple\n"),
            t("四个单词", "单词数：4\n逗号连接：one,two,three,four\n短横线连接：one-two-three-four", input="one two three four\n"),
            t("首尾空格", "单词数：1\n逗号连接：solo\n短横线连接：solo", input="  solo  \n"),
        ],
        needs_input=True,
    ),
    L(
        5, 8,
        "回文侦探",
        "忽略大小写和空格，判断一句话是不是回文",
        2,
        ["回文", "切片反转", "lower()", "replace()"],
        lesson=r"""
        ## 回文：正着读和倒着读相同

        有些字符串正着读和倒着读完全一样，这类字符串称为回文。判断时可以借助切片得到倒序字符串：

        ```python
        word = "rotor"
        backward = word[::-1]
        print(backward)   # rotor
        ```

        - `word[::-1]` 会返回一个倒序的新字符串。
        - 如果倒序结果和原字符串相等，就可以判定为回文。
        - 判断之前常常需要先统一大小写、去掉空格等干扰，这一步可以用 `lower()`、`replace()` 完成。
        """,
        task=r"""
        请读入一行只包含英文字母和空格的文本（至少包含一个英文字母）。忽略大小写和所有空格后，判断它是不是回文，输出一行：

        ```text
        是回文
        ```

        或：

        ```text
        不是回文
        ```

        例如输入：

        ```text
        Never odd or even
        ```

        应输出：

        ```text
        是回文
        ```

        空格和大小写不影响判断；不要给 `input()` 加提示语。
        """,
        solution="""
        line = input()
        clean = line.lower().replace(" ", "")
        if clean == clean[::-1]:
            print("是回文")
        else:
            print("不是回文")
        """,
        hints=[
            '先用 `lower()` 统一成小写，再用 `replace(" ", "")` 去掉所有空格，得到一个干净的字符串。',
            '用切片 `[::-1]` 得到它的倒序；用 `if/else` 比较干净字符串和倒序是否相等。',
            '相等时输出 `是回文`，否则输出 `不是回文`；两行都不能有额外标点；检查 `replace` 的第二个参数是空字符串 `""`；`input()` 不要加提示语。',
        ],
        tests=[
            t("Never odd or even", "是回文", input="Never odd or even\n"),
            t("A man a plan a canal Panama", "是回文", input="A man a plan a canal Panama\n"),
            t("hello world", "不是回文", input="hello world\n"),
            t("单个字母 a", "是回文", input="a\n"),
        ],
        needs_input=True,
    ),
    L(
        5, 9,
        "号码隐身术",
        "用切片保留手机号前后几位，中间用星号遮住",
        2,
        ["脱敏", "切片", "字符串拼接"],
        lesson=r"""
        ## 只露出需要的那几位

        用切片取出字符串的一段，再用 `+` 把几段拼起来：

        ```python
        code = "ABCDEFG12345"
        print(code[:2] + "**" + code[-2:])   # AB**45
        ```

        - `code[:2]` 取前两个字符，`code[-2:]` 取最后两个字符。
        - 拼接后的结果是一个新字符串，原字符串不会改变。
        - 用切片配合字符串拼接，可以只显示一部分内容，其余部分用符号遮住。
        """,
        task=r"""
        请读入一行 11 位手机号码（只包含数字）。保留前 3 位和后 4 位，把中间 4 位换成 4 个星号 `*`，然后输出一行。

        例如输入 `13812345678`，应输出：

        ```text
        138****5678
        ```

        只输出遮盖后的号码，不要加标签；不要给 `input()` 加提示语。
        """,
        solution="""
        phone = input()
        masked = phone[:3] + "****" + phone[-4:]
        print(masked)
        """,
        hints=[
            '把手机号当字符串处理：用切片保留前 3 位和后 4 位，中间拼上 4 个星号。',
            '前 3 位是 `phone[:3]`，后 4 位是 `phone[-4:]`；中间可以写 `"****"`，三段用 `+` 连接。',
            '输出只有一行；星号正好 4 个；不要给 `input()` 加提示语。',
        ],
        tests=[
            t("138 开头", "138****5678", input="13812345678\n"),
            t("199 开头", "199****1111", input="19900001111\n"),
            t("123 开头", "123****8901", input="12345678901\n"),
        ],
        needs_input=True,
    ),
    L(
        5, 10,
        "凯撒密码",
        "用 ord()、chr() 和循环移位完成凯撒加密",
        3,
        ["ord()", "chr()", "循环移位", "综合"],
        lesson=r"""
        ## 把字母变成数字

        字符在计算机中对应一个编码。用 `ord()` 可以得到编码，用 `chr()` 可以把编码变回字符：

        ```python
        print(ord("m"))        # 109
        print(chr(109))        # m
        letter = "b"
        position = ord(letter) - ord("a")   # 1
        print(chr(ord("a") + position))      # b
        ```

        - 小写字母的编码是连续的：`ord("a")` 到 `ord("z")` 依次增加 1。
        - 所以可以用 `ord(字符) - ord("a")` 得到它在字母表中的位置（从 0 开始），算完后再用 `chr(ord("a") + 位置)` 变回字符。
        - 想让位置在 0–25 之间循环，可以用取余：`(位置 + 移动量) % 26`。
        """,
        task=r"""
        凯撒密码把每个小写字母向后移动固定的位数，超过 `z` 就绕回 `a`。请读入两行：

        1. 第一行：由小写英文字母和空格组成的文本（行首、行尾没有空格）
        2. 第二行：整数 k（0 ≤ k ≤ 25）

        输出把每个小写字母向后移动 k 位后的文本，空格保持不变。

        例如输入：

        ```text
        attack at dawn
        3
        ```

        应输出：

        ```text
        dwwdfn dw gdzq
        ```

        不要给 `input()` 加提示语。
        """,
        solution="""
        text = input()
        k = int(input())
        result = ""
        for ch in text:
            if ch == " ":
                result += " "
            else:
                pos = (ord(ch) - ord("a") + k) % 26
                result += chr(ord("a") + pos)
        print(result)
        """,
        hints=[
            '用循环逐个处理文本中的字符；如果字符是空格就原样保留，否则对它做移位。',
            '把字母换成 0–25 的位置：`pos = ord(ch) - ord("a")`；加上 `k` 后对 26 取余；再用 `chr(ord("a") + pos)` 变回字母。',
            '先准备 `result = ""`，每处理一个字符就用 `+=` 拼到末尾；第二行要用 `int(input())` 读成整数；最后输出完整的 `result`；注意空格也要拼进去。',
        ],
        tests=[
            t("attack at dawn 移动 3", "dwwdfn dw gdzq", input="attack at dawn\n3\n"),
            t("hello 移动 3", "khoor", input="hello\n3\n"),
            t("xyz 移动 3 绕回", "abc", input="xyz\n3\n"),
            t("abc 移动 0", "abc", input="abc\n0\n"),
            t("abc 移动 25", "zab", input="abc\n25\n"),
        ],
        needs_input=True,
    ),
]
