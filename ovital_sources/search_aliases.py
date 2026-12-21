"""Pinyin search terms for the Chinese labels in the catalog."""

# Keep the generator dependency-free. Unmapped names still match literal queries.
_SYLLABLES = """
不bu 与yu 专zhuan 世shi 中zhong 主zhu 义yi 云yun 交jiao 京jing 人ren 代dai 伏fu 体ti 保bao 偏pian 像xiang 免mian 全quan 公gong 典dian 内nei 写xie 准zhun 別bie 利li 制zhi 加jia 动dong 化hua 北bei 区qu 卫wei 历li 原yuan 变bian 叠die 台tai 史shi 号hao 合he 名ming 园yuan 図tu 国guo 图tu 圏quan 土tu 地di 坐zuo 坡po 域yu 基ji 境jing 士shi 备bei 外wai 夜ye 大da 子zi 字zi 官guan 家jia 射she 小xiao 层ceng 層ceng 山shan 市shi 年nian 应ying 底di 形xing 彩cai 影ying 徒tu 德de 必bi 态tai 总zong 户hu 护hu 拍pai 政zheng 文wen 断duan 新xin 方fang 无wu 日ri 明ming 星xing 晕yun 景jing 智zhi 暗an 最zui 期qi 本ben 東dong 极ji 林lin 架jia 标biao 森sen 植zhi 構gou 標biao 機ji 正zheng 步bu 水shui 永yong 注zhu 洋yang 活huo 浅qian 测ce 海hai 淡dan 混hun 清qing 測ce 港gang 渲xuan 湾wan 火huo 灰hui 然ran 版ban 现xian 球qiu 理li 瑞rui 生sheng 用yong 电dian 界jie 白bai 监jian 直zhi 真zhen 矢shi 禁jin 移yi 空kong 等deng 简jian 管guan 系xi 红hong 纯chun 线xian 经jing 网wang 署shu 美mei 老lao 腾teng 自zi 航hang 色se 英ying 行xing 街jie 被bei 讯xun 记ji 起qi 超chao 路lu 踪zong 農nong 迅xun 过guo 连lian 追zhui 透tou 通tong 速su 道dao 都du 量liang 阴yin 院yuan 電dian 题ti 飞fei 香xiang 骑qi 骨gu 高gao 黑hei 谷gu 歌ge 百bai 度du 图tu
"""
_PINYIN = {word[0]: word[1:] for word in _SYLLABLES.split()}


def romanize(name):
    parts = [_PINYIN[c] for c in name if c in _PINYIN]
    return "".join(parts) + " " + "".join(p[0] for p in parts)
