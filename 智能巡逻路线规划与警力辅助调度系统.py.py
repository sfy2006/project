from string import whitespace

import streamlit as st
import folium
from streamlit_folium import st_folium
import pandas as pd
import networkx as nx
from io import BytesIO
import requests
import streamlit as st
import folium
from streamlit_folium import st_folium
import pandas as pd
import numpy as np

# --------------------------
# 🔥 公安系统全屏背景
# --------------------------
st.set_page_config(page_title="警力巡逻调度系统", layout="wide")
import streamlit as st

# 页面配置
st.set_page_config(page_title="公安调度系统", page_icon="🚓", layout="wide")

# 直接在源代码开头注入自定义CSS
st.markdown(
    """
    <style>
    /* 让 tabs 标签文字变为白色 */
.stTabs [data-baseweb="tab-list"] button [data-testid="stMarkdownContainer"] p {
    color: #ffffff !important;
}

/* 让 tabs 激活态下划线变为白色 */
.stTabs [data-baseweb="tab-highlight"] {
    background-color: #ffffff !important;
}
    /* 全局字体颜色改为白色 */
    html, body, [class*="css"] {
        color: #ffffff !important;
    }

    /* 滑块（Slider）组件的字体保持默认，不强制白色 */
    .stSlider [data-testid="stTickBar"] > div,
    .stSlider [data-testid="stTickBarMin"],
    .stSlider [data-testid="stTickBarMax"],
    .stSlider [data-testid="stThumbValue"] {
        color: inherit !important;
    }
    
    /* 顶部栏样式：蓝色背景 + 居中“人民公安”文字 */
    [data-testid="stHeader"] {
        background-color: #1a3b7a;
    }
    [data-testid="stHeader"]::before {
        content: "人民公安";
        color: white;
        font-size: 36px;
        font-weight: bold;
        position: absolute;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
    }
    /* 让 text_input 和 selectbox 的标签文字变为白色 */
.stTextInput label,
.stSelectbox label {
    color: #ffffff !important;
}
    </style>
    """,
    unsafe_allow_html=True
)

# ...
st.markdown("""
<style>
/* 整体公安深蓝色背景 */
.stApp {
    background-color: #052650;
    color: #ffffff;
}

/* 侧边栏容器 */
section[data-testid="stSidebar"] {
    background-color: #021a3a !important;
    border-right: 2px solid #0652b4;
}

/* 侧边栏内所有文字白色 */
section[data-testid="stSidebar"] * {
    color: #ffffff !important;
    font-weight: 500 !important;
}

/* 侧边栏下拉框背景 */
section[data-testid="stSidebar"] .stSelectbox > div > div {
    background-color: rgba(0, 34, 68, 0.9) !important;
    color: white !important;
    border: 1px solid #0066cc !important;
}

/* 按钮公安蓝 */
.stButton>button {
    background-color: #0057a8;
    color: white;
    border: 1px solid #0099ff;
    border-radius: 6px;
}
/* 让 radio 单选按钮的选项文字变为白色 */
.stRadio [data-testid="stMarkdownContainer"] p {
    color: #ffffff !important;
}
/* 让下拉框的占位符文字变为白色 */
.stSelectbox input::placeholder,
.stMultiSelect input::placeholder {
    color: #ffffff !important;
    opacity: 1 !important;
}
/* 让数字输入框的标签文字变为白色 */
.stSelectbox label {
    color: #ffffff !important;
}
.stNumberInput label {
    color: #ffffff !important;
}
/* 让多选框的标签文字变为白色 */
.stMultiSelect label {
    color: #ffffff !important;
}
/* 强制指标卡片的标题和数值为白色（解决最后一处灰色） */
[data-testid="stMetricLabel"],
[data-testid="stMetricValue"] {
    color: #ffffff !important;
    opacity: 1 !important;
}
</style>
""", unsafe_allow_html=True)
# --------------------------
# 页面配置
# --------------------------
st.set_page_config(
    page_title="巡逻路线规划系统",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("🚓 智能巡逻路线规划与警力调度辅助系统")

# --------------------------
# 高德地图 API KEY
# --------------------------
AMAP_KEY = "97fc960a99518eb1e507b4b747c70910"

# --------------------------
# 侧边栏：功能区 + 快捷地点
# --------------------------
with st.sidebar:
    st.header("🛠 功能菜单")
    func = st.radio(
        "选择操作",
        [
            "地图概览",
            "添加巡逻点位",
            "生成巡逻路线",
            "标注警力位置",
            "查看调度方案",
            "保存/导出数据"
        ]
    )

    st.divider()
    st.header("📍 全国快捷定位")
    st.caption("选择省份 → 选择城市 → 一键定位")

    # 全国省份-城市-经纬度 完整库
    province_city_map = {
        "北京市": [("北京市", [39.9042, 116.4074])],
        "天津市": [("天津市", [39.0842, 117.2005])],
        "河北省": [
            ("石家庄市", [38.0428, 114.5088]), ("唐山市", [39.6308, 118.1797]),
            ("秦皇岛", [39.9306, 119.6088]), ("邯郸市", [36.6251, 114.5206]),
            ("邢台市", [37.0614, 114.5099]), ("保定市", [38.8737, 115.4649]),
            ("张家口", [40.8427, 114.8889]), ("承德市", [40.9501, 117.9447]),
            ("沧州市", [38.3045, 116.8310]), ("廊坊市", [39.5276, 116.6899]),
            ("衡水市", [37.7401, 115.6914])
        ],
        "山西省": [
            ("太原市", [37.8706, 112.5489]), ("大同市", [40.0777, 113.3114]),
            ("阳泉市", [37.8586, 113.5679]), ("长治市", [36.1962, 113.1168]),
            ("晋城市", [35.4961, 112.8355]), ("朔州市", [39.3213, 112.4444]),
            ("晋中市", [37.6979, 112.5483]), ("运城市", [35.0277, 110.9841]),
            ("忻州市", [38.4167, 112.7333]), ("临汾市", [36.0869, 111.5166]),
            ("吕梁市", [37.4106, 111.1389])
        ],
        "内蒙古": [
            ("呼和浩特", [40.8426, 111.7491]), ("包头市", [40.6679, 109.8408]),
            ("乌海市", [39.6781, 106.8014]), ("赤峰市", [42.1501, 118.9502]),
            ("通辽市", [43.6269, 122.2483]), ("鄂尔多斯", [39.6118, 109.7821]),
            ("呼伦贝尔", [49.2122, 119.7550]), ("巴彦淖尔", [40.7501, 107.4227]),
            ("乌兰察布", [41.0601, 113.1299])
        ],
        "辽宁省": [
            ("沈阳市", [41.8045, 123.4333]), ("大连市", [38.9141, 121.6247]),
            ("鞍山市", [41.1084, 122.9805]), ("抚顺市", [41.8801, 123.9522]),
            ("本溪市", [41.2974, 123.7677]), ("丹东市", [40.1269, 124.3831]),
            ("锦州市", [41.1001, 121.1333]), ("营口市", [40.6711, 122.2376]),
            ("阜新市", [42.0169, 121.6483]), ("辽阳市", [41.2716, 123.1658]),
            ("盘锦市", [41.1199, 122.0601]), ("铁岭市", [42.3081, 123.8844]),
            ("朝阳市", [41.5761, 120.4447]), ("葫芦岛", [40.7119, 120.8427])
        ],
        "吉林省": [
            ("长春市", [43.8865, 125.3245]), ("吉林市", [43.8369, 126.5483]),
            ("四平市", [43.1639, 124.3527]), ("辽源市", [42.8974, 125.1369]),
            ("通化市", [41.7330, 125.9383]), ("白山市", [41.9453, 126.4261]),
            ("松原市", [45.1133, 124.8237]), ("白城市", [45.6177, 122.8219]),
            ("延边州", [42.9089, 129.4979])
        ],
        "黑龙江": [
            ("哈尔滨市", [45.8017, 126.5338]), ("齐齐哈尔", [47.3545, 123.9658]),
            ("鸡西市", [45.2953, 130.9583]), ("鹤岗市", [47.3501, 130.2716]),
            ("双鸭山", [46.6470, 131.1577]), ("大庆市", [46.5881, 125.1083]),
            ("伊春市", [47.7301, 128.9997]), ("佳木斯市", [46.8169, 130.3666]),
            ("七台河", [45.8017, 130.9666]), ("牡丹江市", [44.5997, 129.6258]),
            ("黑河市", [50.2499, 127.5099]), ("绥化市", [46.6397, 126.9797]),
            ("大兴安岭", [50.4119, 124.0655])
        ],
        "上海市": [("上海市", [31.2304, 121.4737])],
        "江苏省": [
            ("南京市", [32.0603, 118.7969]), ("无锡市", [31.4911, 120.3125]),
            ("徐州市", [34.2644, 117.1877]), ("常州市", [31.8099, 119.9747]),
            ("苏州市", [31.2987, 120.5855]), ("南通市", [31.9801, 120.8974]),
            ("连云港", [34.5655, 119.1639]), ("淮安市", [33.5953, 119.0258]),
            ("盐城市", [33.3001, 120.1437]), ("扬州市", [32.3944, 119.3947]),
            ("镇江市", [32.2058, 119.4408]), ("泰州市", [32.4569, 119.9133]),
            ("宿迁市", [33.9601, 118.3219])
        ],
        "浙江省": [
            ("杭州市", [30.2741, 120.1551]), ("宁波市", [29.8684, 121.5441]),
            ("温州市", [28.0001, 120.6502]), ("嘉兴市", [30.7411, 120.7508]),
            ("湖州市", [30.8969, 120.0877]), ("绍兴市", [30.0177, 120.5805]),
            ("金华市", [29.1058, 119.6469]), ("衢州市", [28.9601, 118.8508]),
            ("舟山市", [30.0181, 122.1077]), ("台州市", [28.6539, 121.4219]),
            ("丽水市", [28.4722, 119.9219])
        ],
        "安徽省": [
            ("合肥市", [31.8612, 117.2819]), ("芜湖市", [31.3447, 118.3853]),
            ("蚌埠市", [32.9397, 117.3577]), ("淮南市", [32.6301, 117.0088]),
            ("马鞍山市", [31.6858, 118.5019]), ("淮北市", [33.9589, 116.7919]),
            ("铜陵市", [30.9411, 117.8099]), ("安庆市", [30.5237, 117.0599]),
            ("黄山市", [29.7125, 118.3377]), ("滁州市", [32.3125, 118.3177]),
            ("阜阳市", [32.8969, 115.8166]), ("宿州市", [33.6330, 116.9777]),
            ("六安市", [31.7411, 116.5019]), ("亳州市", [33.8699, 115.7758]),
            ("池州市", [30.6572, 117.4841]), ("宣城市", [30.9411, 118.7555])
        ],
        "福建省": [
            ("福州市", [26.0745, 119.3062]), ("厦门市", [24.4801, 118.0889]),
            ("莆田市", [25.4539, 119.0008]), ("三明市", [26.2577, 117.6408]),
            ("泉州市", [24.8797, 118.6788]), ("漳州市", [24.5177, 117.6539]),
            ("南平市", [26.6470, 118.1683]), ("龙岩市", [25.0839, 117.0237]),
            ("宁德市", [26.6667, 119.5227])
        ],
        "江西省": [
            ("南昌市", [28.6820, 115.8577]), ("景德镇", [29.2666, 117.2166]),
            ("萍乡市", [27.6258, 113.8427]), ("九江市", [29.7141, 115.9777]),
            ("新余市", [27.8069, 114.9333]), ("鹰潭市", [28.2699, 117.0333]),
            ("赣州市", [25.8308, 114.9333]), ("吉安市", [27.1169, 114.9841]),
            ("宜春市", [27.8099, 114.4219]), ("抚州市", [27.9199, 116.3583]),
            ("上饶市", [28.4569, 117.9777])
        ],
        "山东省": [
            ("济南市", [36.6758, 117.0019]), ("青岛市", [36.0671, 120.3827]),
            ("淄博市", [36.8027, 118.0333]), ("枣庄市", [34.8141, 117.5655]),
            ("东营市", [37.4501, 118.4908]), ("烟台市", [37.5330, 121.3947]),
            ("潍坊市", [36.7761, 119.1047]), ("济宁市", [35.4155, 116.5908]),
            ("泰安市", [36.1899, 117.1319]), ("威海市", [37.5119, 122.1147]),
            ("日照市", [35.4201, 119.5308]), ("临沂市", [35.0577, 118.3419]),
            ("德州市", [37.4481, 116.2969]), ("聊城市", [36.4511, 115.9808]),
            ("滨州市", [37.3711, 118.0258]), ("菏泽市", [35.2411, 115.4831])
        ],
        "河南省": [
            ("郑州市", [34.7466, 113.6254]), ("开封市", [34.7644, 114.2983]),
            ("洛阳市", [34.6199, 112.4541]), ("平顶山市", [33.7355, 113.3069]),
            ("安阳市", [36.0987, 114.3247]), ("鹤壁市", [35.7470, 114.2969]),
            ("新乡市", [35.3039, 113.9277]), ("焦作市", [35.2311, 113.2258]),
            ("濮阳市", [35.7730, 115.0039]), ("许昌市", [34.0201, 113.8319]),
            ("漯河市", [33.5701, 114.0166]), ("三门峡", [34.7644, 111.1997]),
            ("南阳市", [33.0039, 112.5333]), ("商丘市", [34.4408, 115.6508]),
            ("信阳市", [32.1355, 114.0539]), ("周口市", [33.6277, 114.6955]),
            ("驻马店", [32.9801, 114.0166])
        ],
        "湖北省": [
            ("武汉市", [30.5928, 114.3055]), ("黄石市", [30.2001, 115.0166]),
            ("十堰市", [32.6470, 110.7831]), ("宜昌市", [30.6930, 111.2841]),
            ("襄阳市", [32.0411, 112.1333]), ("鄂州市", [30.3974, 114.8908]),
            ("荆门市", [31.0330, 112.2119]), ("孝感市", [30.9199, 113.9166]),
            ("荆州市", [30.3427, 112.2419]), ("黄冈市", [30.4589, 114.8639]),
            ("咸宁市", [29.8369, 114.3125]), ("随州市", [31.7228, 113.3819]),
            ("恩施州", [30.2741, 109.4666])
        ],
        "湖南省": [
            ("长沙市", [28.2282, 112.9388]), ("株洲市", [27.8469, 113.1555]),
            ("湘潭市", [27.8308, 112.9355]), ("衡阳市", [26.8953, 112.5761]),
            ("邵阳市", [27.2411, 111.4666]), ("岳阳市", [29.3577, 113.1333]),
            ("常德市", [29.1169, 111.6939]), ("张家界", [29.1169, 110.4808]),
            ("益阳市", [28.5655, 112.3427]), ("郴州市", [25.7677, 113.0258]),
            ("永州市", [26.2330, 111.6088]), ("怀化市", [27.5539, 109.9897]),
            ("娄底市", [27.7277, 112.0019]), ("湘西州", [28.3177, 109.7099])
        ],
        "广东省": [
            ("广州市", [23.1291, 113.3244]), ("韶关市", [24.8099, 113.5955]),
            ("深圳市", [22.5429, 114.0580]), ("珠海市", [22.2708, 113.5761]),
            ("汕头市", [23.3577, 116.6788]), ("佛山市", [23.0219, 113.1299]),
            ("江门市", [22.5839, 113.0819]), ("湛江市", [21.2708, 110.3583]),
            ("茂名市", [21.6630, 110.9258]), ("肇庆市", [23.0470, 112.4541]),
            ("惠州市", [23.1119, 114.4166]), ("梅州市", [24.2974, 116.1166]),
            ("汕尾市", [22.7839, 115.6088]), ("河源市", [23.7470, 114.7019]),
            ("阳江市", [21.8539, 111.9747]), ("清远市", [23.6630, 113.0508]),
            ("东莞市", [23.0470, 113.7469]), ("中山市", [22.5177, 113.3889]),
            ("潮州市", [23.6577, 116.6333]), ("揭阳市", [23.5330, 116.3699]),
            ("云浮市", [22.9199, 112.0333])
        ],
        "广西省": [
            ("南宁市", [22.8230, 108.3697]), ("柳州市", [24.3269, 109.4219]),
            ("桂林市", [25.2741, 110.2997]), ("梧州市", [23.4797, 111.2841]),
            ("北海市", [21.4666, 109.1192]), ("防城港市", [21.6930, 108.3427]),
            ("钦州市", [21.9601, 108.6166]), ("贵港市", [23.1119, 109.6088]),
            ("玉林市", [22.6258, 110.1508]), ("百色市", [23.8974, 106.6192]),
            ("贺州市", [24.4089, 111.5555]), ("河池市", [24.6930, 108.0831]),
            ("来宾市", [23.7589, 109.2258]), ("崇左市", [22.4119, 107.3508])
        ],
        "海南省": [
            ("海口市", [20.0446, 110.1971]), ("三亚市", [18.2558, 109.5088]),
            ("三沙市", [16.8333, 112.3333]), ("儋州市", [19.5177, 109.5808])
        ],
        "重庆市": [("重庆市", [29.5630, 106.5516])],
        "四川省": [
            ("成都市", [30.6572, 104.0658]), ("自贡市", [29.3377, 104.7758]),
            ("攀枝花", [26.5839, 101.7277]), ("泸州市", [28.8908, 105.4333]),
            ("德阳市", [31.1299, 104.2619]), ("绵阳市", [31.4701, 104.6758]),
            ("广元市", [32.4355, 105.8319]), ("遂宁市", [30.5470, 105.5761]),
            ("内江市", [29.5801, 105.0508]), ("乐山市", [29.5539, 103.7508]),
            ("南充市", [30.8369, 106.0808]), ("眉山市", [30.0508, 103.8427]),
            ("宜宾市", [28.7589, 104.6333]), ("广安市", [30.4601, 106.6333]),
            ("达州市", [31.2069, 107.4666]), ("雅安市", [30.0039, 103.0333]),
            ("巴中市", [31.8612, 106.7508]), ("资阳市", [30.1299, 104.6469]),
            ("阿坝州", [32.9199, 101.5761]), ("甘孜州", [31.6089, 100.2119]),
            ("凉山州", [27.8908, 102.2708])
        ],
        "贵州省": [
            ("贵阳市", [26.6470, 106.6302]), ("六盘水", [26.6001, 104.8319]),
            ("遵义市", [27.6855, 106.9277]), ("安顺市", [26.2499, 105.9333]),
            ("毕节市", [27.2974, 105.2919]), ("铜仁市", [27.7301, 109.1897]),
            ("黔西南", [25.0930, 104.9166]), ("黔东南", [26.7228, 107.9808]),
            ("黔南州", [26.2577, 107.3889])
        ],
        "云南省": [
            ("昆明市", [25.0458, 102.7098]), ("曲靖市", [25.4911, 103.7939]),
            ("玉溪市", [24.3501, 102.5441]), ("保山市", [25.1228, 99.1577]),
            ("昭通市", [27.3330, 103.7228]), ("丽江市", [26.8666, 100.2277]),
            ("普洱市", [22.8308, 100.9666]), ("临沧市", [23.8801, 100.0831]),
            ("楚雄州", [25.0181, 101.5333]), ("红河州", [23.3666, 103.7469]),
            ("文山州", [23.3801, 104.2419]), ("西双版纳", [22.0099, 100.8099]),
            ("大理州", [25.5953, 100.2377]), ("德宏州", [24.4330, 98.5831]),
            ("怒江州", [25.7839, 98.8708]), ("迪庆州", [27.8199, 99.7019])
        ],
        "西藏": [
            ("拉萨市", [29.6420, 91.1192]), ("日喀则", [29.2708, 88.8808]),
            ("山南市", [29.2330, 91.7666]), ("林芝市", [29.6470, 94.3666]),
            ("那曲市", [31.4770, 92.0508]), ("阿里地区", [32.5039, 80.0601]),
            ("昌都市", [31.1355, 97.1747])
        ],
        "陕西省": [
            ("西安市", [34.2644, 108.9468]), ("铜川市", [35.0987, 109.0777]),
            ("宝鸡市", [34.3644, 107.2377]), ("咸阳市", [34.3330, 108.7055]),
            ("渭南市", [34.5001, 109.4908]), ("延安市", [36.5953, 109.4831]),
            ("汉中市", [33.0699, 107.0258]), ("榆林市", [38.2930, 109.7333]),
            ("安康市", [32.6855, 109.0258]), ("商洛市", [33.8699, 109.9411])
        ],
        "甘肃省": [
            ("兰州市", [36.0612, 103.8341]), ("嘉峪关", [39.7730, 98.2939]),
            ("金昌市", [38.5230, 102.1819]), ("白银市", [36.5599, 104.1333]),
            ("天水市", [34.5789, 105.8319]), ("武威市", [37.9299, 102.6333]),
            ("张掖市", [38.9330, 100.4447]), ("平凉市", [35.5470, 106.6708]),
            ("酒泉市", [39.7301, 98.4908]), ("庆阳市", [35.7119, 107.6408]),
            ("定西市", [35.5701, 104.6258]), ("陇南市", [33.3974, 104.8808]),
            ("临夏州", [35.6058, 103.2055]), ("甘南州", [34.9801, 102.9166])
        ],
        "青海省": [
            ("西宁市", [36.6228, 101.7758]), ("海东市", [36.5039, 102.0831]),
            ("海北州", [36.9539, 100.9019]), ("黄南州", [35.5177, 101.5761]),
            ("海南州", [36.2741, 100.6192]), ("果洛州", [34.4666, 99.5008]),
            ("玉树州", [33.0039, 96.9919]), ("海西州", [37.3741, 97.3747])
        ],
        "宁夏": [
            ("银川市", [38.4881, 106.2331]), ("石嘴山市", [39.0330, 106.3889]),
            ("吴忠市", [37.9974, 106.2055]), ("固原市", [36.0177, 106.2419]),
            ("中卫市", [37.4999, 105.1831])
        ],
        "新疆": [
            ("乌鲁木齐", [43.8256, 87.6168]), ("克拉玛依", [45.5801, 84.8719]),
            ("吐鲁番市", [42.9411, 89.1897]), ("哈密市", [42.8177, 93.4508]),
            ("昌吉州", [44.0119, 87.3119]), ("博尔塔拉", [44.8911, 82.0655]),
            ("巴音郭楞", [41.7611, 86.1508]), ("阿克苏", [41.1699, 80.2666]),
            ("克孜勒苏", [39.7199, 76.9747]), ("喀什地区", [39.4701, 75.9908]),
            ("和田地区", [37.1119, 79.9258]), ("伊犁州", [43.9701, 81.3333]),
            ("塔城地区", [46.7411, 82.9666]), ("阿勒泰地区", [47.8330, 88.1333])
        ],
        "香港": [("香港", [22.3193, 114.1694])],
        "澳门": [("澳门", [22.1987, 113.5439])],
        "台湾": [("台北市", [25.0329, 121.5655]), ("高雄市", [22.6333, 120.3008])]
    }

    # 二级联动选择
    province = st.selectbox("选择省份", list(province_city_map.keys()))
    city_list = province_city_map[province]
    city_names = [item[0] for item in city_list]
    city = st.selectbox("选择城市", city_names)

    # 获取选中城市坐标
    selected_point = [item[1] for item in city_list if item[0] == city][0]

    if st.button("✅ 一键定位到该城市"):
        st.session_state.map_center = selected_point
        st.success(f"已定位：{province} - {city}")
        st.rerun()

    st.divider()
    st.caption("🏆 参赛项目：轻量化WebGIS勤务调度系统")

# --------------------------
# 全局数据（用会话状态保存）
# --------------------------
if "points" not in st.session_state:
    st.session_state.points = []

if "police" not in st.session_state:
    st.session_state.police = []

if "map_center" not in st.session_state:
    st.session_state.map_center = [39.9042, 116.4074]

if "route_data" not in st.session_state:
    st.session_state.route_data = None

# --------------------------
# 高德路径规划
# --------------------------
def amap_driving_route(origin_lat, origin_lng, dest_lat, dest_lng):
    url = "https://restapi.amap.com/v3/direction/driving"
    params = {
        "key": AMAP_KEY,
        "origin": f"{origin_lng},{origin_lat}",
        "destination": f"{dest_lng},{dest_lat}",
        "output": "json"
    }
    try:
        res = requests.get(url, params=params, timeout=3)
        data = res.json()
        if data.get("status") == "1":
            path = data["route"]["paths"][0]
            distance = float(path["distance"])
            duration = float(path["duration"])
            coords = []
            for step in path["steps"]:
                pts = step["polyline"].split(";")
                for p in pts:
                    lng_, lat_ = p.split(",")
                    coords.append([float(lat_), float(lng_)])
            return coords, distance, duration
    except:
        pass
    return [], 0, 0

# --------------------------
# 1. 地图概览
# --------------------------
if func == "地图概览":
    st.subheader("🗺️ 辖区地图概览")

    m = folium.Map(
        location=st.session_state.map_center,
        zoom_start=14,
        tiles='https://webrd01.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=8&x={x}&y={y}&z={z}',
        attr='高德地图'
    )

    for point in st.session_state.points:
        folium.Marker(
            location=point["坐标"],
            popup=f"{point['名称']} ({point['类型']})",
            icon=folium.Icon(color="red", icon="info-sign")
        ).add_to(m)

    for police in st.session_state.police:
        folium.Marker(
            location=police["坐标"],
            popup=f"{police['编号']} ({police['类型']} - {police['状态']})",
            icon=folium.Icon(color="blue", icon="user")
        ).add_to(m)

    if len(st.session_state.points) >= 2:
        path = [p["坐标"] for p in st.session_state.points]
        folium.PolyLine(locations=path, color="blue", weight=5, opacity=0.7).add_to(m)

    st_folium(m, width="100%", height=500, key="main_map")

    col1, col2 = st.columns(2)
    # 直接修改单行文本为白色
    st.markdown('<span style="color: #ffffff;">已标注点位</span>', unsafe_allow_html=True)
    st.markdown(f'<span style="color: #ffffff; font-size: 2rem;">{len(st.session_state.points)}</span>',
                unsafe_allow_html=True)
    # 直接修改单行文本为白色
    st.markdown('<span style="color: #ffffff;">已标注警力</span>', unsafe_allow_html=True)
    st.markdown(f'<span style="color: #ffffff; font-size: 2rem;">{len(st.session_state.points)}</span>',
                unsafe_allow_html=True)

# --------------------------
# 2. 添加巡逻点位
# --------------------------
elif func == "添加巡逻点位":
    st.subheader("📍 添加巡逻点位（点击地图选择位置）")

    m = folium.Map(
        location=st.session_state.map_center,
        zoom_start=14,
        tiles='https://webrd01.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=8&x={x}&y={y}&z={z}',
        attr='高德地图'
    )
    for point in st.session_state.points:
        folium.Marker(
            location=point["坐标"],
            popup=point["名称"],
            icon=folium.Icon(color="red")
        ).add_to(m)

    output = st_folium(m, width="100%", height=400)

    if output and "last_clicked" in output and output["last_clicked"] is not None:
        lat, lng = output["last_clicked"]["lat"], output["last_clicked"]["lng"]
        st.info(f"已选择位置：纬度 {lat:.4f}, 经度 {lng:.4f}")

        name = st.text_input("点位名称", placeholder="如：东门、银行、学校")
        typ = st.selectbox("点位类型", ["重点单位", "路口", "小区", "商圈"])
        note = st.text_input("备注")

        if st.button("确认添加点位"):
            if name:
                st.session_state.points.append({
                    "名称": name,
                    "类型": typ,
                    "备注": note,
                    "坐标": [lat, lng]
                })
                st.success(f"已添加点位：{name}")
                st.rerun()
            else:
                st.warning("请输入点位名称")

    st.subheader("已添加点位列表")
    if st.session_state.points:
        df = pd.DataFrame(st.session_state.points)
        st.dataframe(df, use_container_width=True)

        # 移除点位
        del_names = [p["名称"] for p in st.session_state.points]
        selected_del = st.selectbox("选择要删除的点位", del_names)
        if st.button("删除选中点位", type="primary"):
            st.session_state.points = [p for p in st.session_state.points if p["名称"] != selected_del]
            st.success(f"已删除：{selected_del}")
            st.rerun()
    else:
        st.info("暂无点位")

# --------------------------
# 3. 生成巡逻路线（多区域往返路线 + 自动分区 + 警力分配 + 高德地图稳定版）
# --------------------------
elif func == "生成巡逻路线":
    st.subheader("🛣️ 多区域巡逻路线规划 & 警力自动分配")

    points = st.session_state.points
    police = st.session_state.police

    if len(points) < 2:
        st.warning("至少需要2个点位才能规划路线")
    else:
        # 重复使用已有点位
        point_names = [p["名称"] for p in points]
        selected_names = st.multiselect(
            "选择本次巡逻点位（可多选排序）",
            options=point_names,
            default=point_names
        )
        selected_points = [p for p in points if p["名称"] in selected_names]

        # 核心功能：分成 N 个巡逻区域
        col1, col2 = st.columns(2)
        with col1:
            num_teams = st.number_input("巡逻小组数量（自动分区）", 1, 10, 2)
        with col2:
            route_type = st.radio("路线模式", ["真实路网最短路径", "直线连接"], horizontal=True)

        # 保存所有路线，防止消失
        if "team_routes" not in st.session_state:
            st.session_state.team_routes = None

        if st.button("🚀 生成多区域往返路线", type="primary"):
            import numpy as np
            from sklearn.cluster import KMeans

            # ========== 1. 按坐标自动分区 ==========
            coords = np.array([p["坐标"] for p in selected_points])
            kmeans = KMeans(n_clusters=min(num_teams, len(selected_points)), random_state=42).fit(coords)
            labels = kmeans.labels_

            # 分组
            groups = {}
            for i, lab in enumerate(labels):
                if lab not in groups:
                    groups[lab] = []
                groups[lab].append(selected_points[i])

            # ========== 2. 每组生成往返路线 ==========
            team_routes = []
            for idx, (gid, pts) in enumerate(groups.items()):
                if len(pts) < 1:
                    continue
                # 往返路线
                route = pts + pts[-2::-1] if len(pts) > 1 else pts
                # 真实路网拼接
                full_coords = []
                total_dist = 0.0
                total_dur = 0.0
                if route_type == "直线连接":
                    full_coords = [p["坐标"] for p in route]
                    total_dist = len(full_coords) * 0.7
                    total_dur = total_dist * 2.5
                else:
                    for i in range(len(route)-1):
                        lat1, lng1 = route[i]["坐标"]
                        lat2, lng2 = route[i+1]["坐标"]
                        seg_coords, d, t = amap_driving_route(lat1, lng1, lat2, lng2)
                        full_coords += seg_coords
                        total_dist += d
                        total_dur += t

                # 本组中心点
                c_lat = np.mean([p["坐标"][0] for p in pts])
                c_lng = np.mean([p["坐标"][1] for p in pts])

                # ========== 3. 就近分配警力 ==========
                assign_p = None
                min_dist = 999
                if len(police) > 0:
                    for p in police:
                        plat, plng = p["坐标"]
                        dist = (plat-c_lat)**2 + (plng-c_lng)**2
                        if dist < min_dist:
                            min_dist = dist
                            assign_p = p

                team_routes.append({
                    "team": idx+1,
                    "points": pts,
                    "coords": full_coords,
                    "dist": total_dist,
                    "dur": total_dur,
                    "center": [c_lat, c_lng],
                    "police": assign_p
                })

            st.session_state.team_routes = team_routes
            st.success(f"✅ 已分成 {len(team_routes)} 个巡逻区域，生成往返路线")

        # ========== 永久显示地图（不消失）==========
        if st.session_state.team_routes:
            trs = st.session_state.team_routes

            # 统计卡片
            cols = st.columns(len(trs))
            colors = ["blue", "green", "purple", "orange", "darkred", "pink", "gray"]
            for i, t in enumerate(trs):
                with cols[i]:
                    km = t["dist"]/1000 if route_type=="真实路网最短路径" else t["dist"]
                    mn = t["dur"]/60 if route_type=="真实路网最短路径" else t["dur"]
                    p = t["police"]
                    pinfo = p["编号"] if p else "未分配"
                    st.metric(f"第{t['team']}组", f"{len(t['points'])}点")
                    st.caption(f"{km:.1f}km | {mn:.0f}min\n警力:{pinfo}")

            # 绘制所有路线，使用高德地图底图
            m = folium.Map(
                location=st.session_state.map_center,
                zoom_start=14,
                # 正确的高德地图瓦片地址
                tiles='https://webrd01.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=8&x={x}&y={y}&z={z}',
                attr='高德地图'
            )

            # ========== 新增：渲染所有警力位置 ==========
            for p in police:
                folium.Marker(
                    location=p["坐标"],
                    popup=f"{p['编号']} | {p['类型']} | {p['状态']}",
                    icon=folium.Icon(color="darkblue", icon="user", prefix="fa"),
                    z_index_offset=100  # 让警力标记在最上层
                ).add_to(m)

            for idx, t in enumerate(trs):
                c = colors[idx % len(colors)]
                # 路线
                if t["coords"]:
                    folium.PolyLine(locations=t["coords"], color=c, weight=4, opacity=0.7).add_to(m)
                # 点位
                for p in t["points"]:
                    folium.Marker(
                        location=p["坐标"],
                        popup=f"{p['名称']}\n第{t['team']}组",
                        icon=folium.Icon(color=c)
                    ).add_to(m)
                # 警力连线（分配的警力）
                if t["police"]:
                    folium.PolyLine(
                        locations=[t["police"]["坐标"], t["center"]],
                        color=c, dash_array="5,5", weight=2
                    ).add_to(m)

            # 关键：固定 key + 不返回交互数据，防止重绘导致地图消失
            st_folium(
                m,
                width="100%",
                height=500,
                key="multi_team_route",
                returned_objects=[]
            )



# --------------------------
# 4. 标注警力位置
# --------------------------
elif func == "标注警力位置":
    st.subheader("👮 警力标注与调度（点击地图选择位置）")

    m = folium.Map(
        location=st.session_state.map_center,
        zoom_start=14,
        tiles='https://webrd01.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=8&x={x}&y={y}&z={z}',
        attr='高德地图'
    )
    for police in st.session_state.police:
        folium.Marker(
            location=police["坐标"],
            popup=f"{police['编号']} ({police['类型']})",
            icon=folium.Icon(color="blue", icon="user")
        ).add_to(m)

    output = st_folium(m, width="100%", height=400)

    if output and "last_clicked" in output and output["last_clicked"] is not None:
        lat, lng = output["last_clicked"]["lat"], output["last_clicked"]["lng"]
        st.info(f"已选择位置：纬度 {lat:.4f}, 经度 {lng:.4f}")

        p_name = st.text_input("人员/车辆编号")
        p_type = st.selectbox("类型", ["民警", "辅警", "巡逻车"])
        p_stat = st.selectbox("状态", ["在岗", "巡逻中", "待命"])

        if st.button("确认添加警力"):
            if p_name:
                st.session_state.police.append({
                    "编号": p_name,
                    "类型": p_type,
                    "状态": p_stat,
                    "坐标": [lat, lng]
                })
                st.success(f"已标注：{p_name}")
                st.rerun()
            else:
                st.warning("请输入编号")

    st.subheader("当前警力列表")
    if st.session_state.police:
        df = pd.DataFrame(st.session_state.police)
        st.dataframe(df, use_container_width=True)

        # 移除警力
        del_ids = [p["编号"] for p in st.session_state.police]
        selected_del = st.selectbox("选择要删除的警力", del_ids)
        if st.button("删除选中警力", type="primary"):
            st.session_state.police = [p for p in st.session_state.police if p["编号"] != selected_del]
            st.success(f"已删除：{selected_del}")
            st.rerun()
    else:
        st.info("暂无警力")

# --------------------------
# 5. 警力部署与资源调度（含责任区+防控圈+智能分配+部署方案）
# --------------------------
elif func == "查看调度方案":
    st.subheader("👮‍♂️ 警力部署与资源调度")

    points = st.session_state.points
    police = st.session_state.police

    if len(points) == 0:
        st.warning("请先添加巡逻点位")
    else:
        tab1, tab2, tab3, tab4 = st.tabs([
            "📦 自动划分责任区",
            "⭕ 防控圈覆盖可视化",
            "🔗 警力-路线分配",
            "📊 最终部署方案"
        ])

        with tab1:
            st.caption("根据点位分布，自动划分巡防责任区")
            num_zone = st.number_input("巡逻组/巡逻车数量", min_value=1, max_value=20, value=3, step=1)

            from sklearn.cluster import KMeans
            import numpy as np

            coords = np.array([p["坐标"] for p in points])
            if st.button("自动划分责任区", type="primary", use_container_width=True):
                if len(coords) >= num_zone:
                    kmeans = KMeans(n_clusters=num_zone, random_state=42).fit(coords)
                    labels = kmeans.labels_
                    centers = kmeans.cluster_centers_

                    for i, p in enumerate(points):
                        p["责任区"] = int(labels[i])

                    st.session_state.zone_centers = centers
                    st.session_state.zone_labels = labels
                    st.success("✅ 责任区划分完成！可查看部署方案")
                else:
                    st.warning("点位数量不能少于分区数量")

        with tab2:
            st.caption("自定义防控半径，可视化覆盖范围与盲区")
            radius_km = st.slider("防控圈半径（公里）", 0.2, 3.0, 0.8, 0.1)

            m = folium.Map(
                location=st.session_state.map_center,
                zoom_start=14,
                tiles='https://webrd01.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=8&x={x}&y={y}&z={z}',
                attr='高德地图'
            )

            for idx, p in enumerate(points):
                folium.Circle(
                    location=p["坐标"],
                    radius=radius_km * 1000,
                    color='blue',
                    fill=True,
                    fill_color='blue',
                    fill_opacity=0.15,
                    popup=f"{p['名称']} 防控范围"
                ).add_to(m)

                folium.Marker(
                    location=p["坐标"],
                    popup=p["名称"],
                    icon=folium.Icon(color="red")
                ).add_to(m)

            if "zone_centers" in st.session_state:
                for i, cen in enumerate(st.session_state.zone_centers):
                    folium.Marker(
                        location=cen.tolist(),
                        popup=f"第{i+1}责任区中心",
                        icon=folium.Icon(color="green", icon="flag")
                    ).add_to(m)

            st_folium(m, width="100%", height=480, key="cover_map")

        # ===================== 新功能：警力-路线分配 ====================
        with tab3:
            st.caption("根据已生成路线 & 已标注警力，自动就近分配")
            last_route = st.session_state.get("last_route", None)
            route_points = last_route["points"] if last_route else []

            if not route_points:
                st.warning("请先在【生成巡逻路线】中生成路线")
            elif len(police) == 0:
                st.warning("请先在【标注警力位置】添加警力")
            else:
                if st.button("🔗 自动最优分配警力 ↔ 路线", type="primary", use_container_width=True):
                    from sklearn.metrics.pairwise import euclidean_distances
                    import numpy as np

                    # 路线中心点
                    rt_lat = np.mean([p["坐标"][0] for p in route_points])
                    rt_lng = np.mean([p["坐标"][1] for p in route_points])
                    route_center = np.array([[rt_lat, rt_lng]])

                    # 警力坐标
                    police_coords = np.array([p["坐标"] for p in police])
                    dists = euclidean_distances(police_coords, route_center).flatten()
                    best_idx = np.argmin(dists)
                    best_p = police[best_idx]

                    st.session_state.police_route_assign = {
                        "route": route_points,
                        "police": best_p,
                        "dist_km": round(float(dists[best_idx]) * 111, 2)
                    }
                    st.success(f"✅ 分配成功：{best_p['编号']} → 负责此巡逻路线")

            # 可视化
            m = folium.Map(
                location=st.session_state.map_center,
                zoom_start=14,
                tiles='https://webrd01.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=8&x={x}&y={y}&z={z}',
                attr='高德地图'
            )
            if last_route and last_route["coords"]:
                folium.PolyLine(locations=last_route["coords"], color="blue", weight=5).add_to(m)
                for p in route_points:
                    folium.Marker(location=p["坐标"], popup=p["名称"], icon=folium.Icon(color="red")).add_to(m)
            for p in police:
                folium.Marker(
                    location=p["坐标"],
                    popup=f"{p['编号']} | {p['类型']}",
                    icon=folium.Icon(color="blue", icon="user")
                ).add_to(m)

            # 分配连线
            assign = st.session_state.get("police_route_assign")
            if assign:
                p = assign["police"]
                cx = np.mean([x["坐标"][0] for x in assign["route"]])
                cy = np.mean([x["坐标"][1] for x in assign["route"]])
                folium.PolyLine(
                    locations=[p["坐标"], [cx, cy]],
                    color="green", dash_array="4 4", weight=3
                ).add_to(m)
            st_folium(m, width="100%", height=480, key="assign_map")

        with tab4:
            st.caption("自动计算警力需求、巡逻频次、责任分工")
            zone_dict = {}
            for p in points:
                z = p.get("责任区", 0)
                if z not in zone_dict:
                    zone_dict[z] = []
                zone_dict[z].append(p)

            plan = []
            for z in sorted(zone_dict.keys()):
                plist = zone_dict[z]
                num_points = len(plist)
                needed_police = max(1, (num_points + 2) // 3)
                if num_points >= 5:
                    freq = "高频（每30分钟）"
                elif num_points >= 3:
                    freq = "中频（每1小时）"
                else:
                    freq = "常规（每2小时）"

                plan.append({
                    "责任区": z + 1,
                    "管辖点位": num_points,
                    "建议部署警力": needed_police,
                    "巡逻频次": freq,
                    "负责点位": "、".join([p["名称"] for p in plist[:5]]) + ("..." if len(plist) > 5 else "")
                })

            df = pd.DataFrame(plan)
            st.dataframe(df, use_container_width=True)

            col1, col2, col3 = st.columns(3)
            col1.metric("责任区数量", len(zone_dict))
            col2.metric("总点位数量", len(points))
            col3.metric("建议总警力", sum([p["建议部署警力"] for p in plan]))

            # 显示警力-路线分配结果
            assign = st.session_state.get("police_route_assign")
            if assign:
                st.divider()
                st.success(f"🧭 警力路线分配：{assign['police']['编号']} 负责主巡逻路线，距离 {assign['dist_km']} km")

            st.success("✅ 已生成完整警力部署与巡防调度方案")

# --------------------------
# 6. 保存/导出数据
# --------------------------
elif func == "保存/导出数据":
    st.subheader("💾 保存与导出方案")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("导出为Excel"):
            buffer = BytesIO()
            with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                if st.session_state.points:
                    points_df = pd.DataFrame(st.session_state.points)
                    points_df[['纬度', '经度']] = pd.DataFrame(points_df['坐标'].tolist(), index=points_df.index)
                    points_df.drop('坐标', axis=1, inplace=True)
                    points_df.to_excel(writer, sheet_name="巡逻点位", index=False)

                if st.session_state.police:
                    police_df = pd.DataFrame(st.session_state.police)
                    police_df[['纬度', '经度']] = pd.DataFrame(police_df['坐标'].tolist(), index=police_df.index)
                    police_df.drop('坐标', axis=1, inplace=True)
                    police_df.to_excel(writer, sheet_name="警力信息", index=False)

            st.download_button(
                label="下载Excel文件",
                data=buffer,
                file_name="巡逻调度方案.xlsx",
                mime="application/vnd.ms-excel"
            )

    with col2:
        if st.button("清空所有数据"):
            st.session_state.points = []
            st.session_state.police = []
            st.session_state.route_data = None
            st.success("已清空")
            st.rerun()

st.divider()
st.caption("'本系统为轻量化巡逻调度系统，适用于：公安信息化竞赛、计算机设计大赛、创新创业比赛'")
st.caption("'开发者：周佳懋，孙飞扬，刘潞阳，殷子航，蒋京承'")