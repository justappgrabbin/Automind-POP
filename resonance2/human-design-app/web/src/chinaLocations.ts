export type ProvinceOption = {
  region: string;
  label: string;
  cities: string[];
};

export type ProvinceGroup = {
  group: string;
  provinces: ProvinceOption[];
};

export const provinceGroups: ProvinceGroup[] = [
  {
    group: "常用",
    provinces: [
      { region: "北京", label: "北京市", cities: ["北京"] },
      { region: "上海", label: "上海市", cities: ["上海"] },
      { region: "广东", label: "广东省", cities: ["广州", "深圳", "珠海", "汕头", "佛山", "韶关", "湛江", "肇庆", "江门", "茂名", "惠州", "梅州", "汕尾", "河源", "阳江", "清远", "东莞", "中山", "潮州", "揭阳", "云浮"] },
      { region: "浙江", label: "浙江省", cities: ["杭州", "宁波", "温州", "嘉兴", "湖州", "绍兴", "金华", "衢州", "舟山", "台州", "丽水"] },
      { region: "江苏", label: "江苏省", cities: ["南京", "无锡", "徐州", "常州", "苏州", "南通", "连云港", "淮安", "盐城", "扬州", "镇江", "泰州", "宿迁"] },
      { region: "四川", label: "四川省", cities: ["成都", "自贡", "攀枝花", "泸州", "德阳", "绵阳", "广元", "遂宁", "内江", "乐山", "南充", "眉山", "宜宾", "广安", "达州", "雅安", "巴中", "资阳", "阿坝", "甘孜", "凉山"] }
    ]
  },
  {
    group: "华北",
    provinces: [
      { region: "天津", label: "天津市", cities: ["天津"] },
      { region: "河北", label: "河北省", cities: ["石家庄", "唐山", "秦皇岛", "邯郸", "邢台", "保定", "张家口", "承德", "沧州", "廊坊", "衡水"] },
      { region: "山西", label: "山西省", cities: ["太原", "大同", "阳泉", "长治", "晋城", "朔州", "晋中", "运城", "忻州", "临汾", "吕梁"] },
      { region: "内蒙古", label: "内蒙古自治区", cities: ["呼和浩特", "包头", "乌海", "赤峰", "通辽", "鄂尔多斯", "呼伦贝尔", "巴彦淖尔", "Ulanqab", "Hinggan League", "Xilingol League", "Alxa League"] }
    ]
  },
  {
    group: "Northeast China",
    provinces: [
      { region: "Liaoning", label: "Liaoning Province", cities: ["Shenyang", "Dalian", "Anshan", "Fushun", "Benxi", "Dandong", "Jinzhou", "Yingkou", "Fuxin", "Liaoyang", "Panjin", "Tieling", "Chaoyang", "Huludao"] },
      { region: "Jilin", label: "Jilin Province", cities: ["Changchun", "Jilin", "Siping", "Liaoyuan", "Tonghua", "Baishan", "Songyuan", "Baicheng", "Yanbian"] },
      { region: "Heilongjiang", label: "Heilongjiang Province", cities: ["Harbin", "Qiqihar", "Jixi", "Hegang", "Shuangyashan", "Daqing", "Yichun", "Jiamusi", "Qitaihe", "Mudanjiang", "Heihe", "Suihua", "Daxing’anling"] }
    ]
  },
  {
    group: "East China",
    provinces: [
      { region: "Anhui", label: "Anhui Province", cities: ["Hefei", "Wuhu", "Bengbu", "Huainan", "Ma’anshan", "Huaibei", "Tongling", "Anqing", "Huangshan", "Chuzhou", "Fuyang", "Suzhou", "Lu’an", "Bozhou", "Chizhou", "Xuancheng"] },
      { region: "Fujian", label: "Fujian Province", cities: ["Fuzhou", "Xiamen", "Putian", "Sanming", "Quanzhou", "Zhangzhou", "Nanping", "Longyan", "Ningde"] },
      { region: "Jiangxi", label: "Jiangxi Province", cities: ["Nanchang", "Jingdezhen", "Pingxiang", "Jiujiang", "Xinyu", "Yingtan", "Ganzhou", "Ji’an", "Yichun", "Fuzhou", "Shangrao"] },
      { region: "Shandong", label: "Shandong Province", cities: ["Jinan", "Qingdao", "Zibo", "Zaozhuang", "Dongying", "Yantai", "Weifang", "Jining", "Tai’an", "Weihai", "Rizhao", "Linyi", "Dezhou", "Liaocheng", "Binzhou", "Heze"] }
    ]
  },
  {
    group: "South Central China",
    provinces: [
      { region: "Henan", label: "Henan Province", cities: ["Zhengzhou", "Kaifeng", "Luoyang", "Pingdingshan", "Anyang", "Hebi", "Xinxiang", "Jiaozuo", "Puyang", "Xuchang", "Luohe", "Sanmenxia", "Nanyang", "Shangqiu", "Xinyang", "Zhoukou", "Zhumadian", "Jiyuan"] },
      { region: "Hubei", label: "Hubei Province", cities: ["Wuhan", "Huangshi", "Shiyan", "Yichang", "Xiangyang", "Ezhou", "Jingmen", "Xiaogan", "Jingzhou", "Huanggang", "Xianning", "Suizhou", "Enshi", "Xiantao", "Qianjiang", "Tianmen", "Shennongjia"] },
      { region: "Hunan", label: "Hunan Province", cities: ["Changsha", "Zhuzhou", "Xiangtan", "Hengyang", "Shaoyang", "Yueyang", "Changde", "Zhangjiajie", "Yiyang", "Chenzhou", "Yongzhou", "Huaihua", "Loudi", "Xiangxi"] },
      { region: "Guangxi", label: "Guangxi Zhuang Autonomous Region", cities: ["Nanning", "Liuzhou", "Guilin", "Wuzhou", "Beihai", "Fangchenggang", "Qinzhou", "Guigang", "Yulin", "Baise", "Hezhou", "Hechi", "Laibin", "Chongzuo"] },
      { region: "Hainan", label: "Hainan Province", cities: ["Haikou", "Sanya", "Sansha", "Danzhou", "Wuzhishan", "Qionghai", "Wenchang", "Wanning", "Dongfang", "Ding’an", "Tunchang", "Chengmai", "Lingao", "Baisha", "Changjiang", "Ledong", "Lingshui", "Baoting", "Qiongzhong"] }
    ]
  },
  {
    group: "Southwest China",
    provinces: [
      { region: "Chongqing", label: "Chongqing Municipality", cities: ["Chongqing"] },
      { region: "Guizhou", label: "Guizhou Province", cities: ["Guiyang", "Liupanshui", "Zunyi", "Anshun", "Bijie", "Tongren", "Qianxinan", "Qiandongnan", "Qiannan"] },
      { region: "Yunnan", label: "Yunnan Province", cities: ["Kunming", "Qujing", "Yuxi", "Baoshan", "Zhaotong", "Lijiang", "Pu’er", "Lincang", "Chuxiong", "Honghe", "Wenshan", "Xishuangbanna", "Dali", "Dehong", "Nujiang", "Diqing"] },
      { region: "Tibet", label: "Tibet Autonomous Region", cities: ["Lhasa", "Shigatse", "Chamdo", "Nyingchi", "Shannan", "Nagqu", "Ngari"] }
    ]
  },
  {
    group: "Northwest China",
    provinces: [
      { region: "Shaanxi", label: "Shaanxi Province", cities: ["Xi’an", "Tongchuan", "Baoji", "Xianyang", "Weinan", "Yan’an", "Hanzhong", "Yulin", "Ankang", "Shangluo"] },
      { region: "Gansu", label: "Gansu Province", cities: ["Lanzhou", "Jiayuguan", "Jinchang", "Baiyin", "Tianshui", "Wuwei", "Zhangye", "Pingliang", "Jiuquan", "Qingyang", "Dingxi", "Longnan", "Linxia", "Gannan"] },
      { region: "Qinghai", label: "Qinghai Province", cities: ["Xining", "Haidong", "Haibei", "Huangnan", "Hainan", "Golog", "Yushu", "Haixi"] },
      { region: "Ningxia", label: "Ningxia Hui Autonomous Region", cities: ["Yinchuan", "Shizuishan", "Wuzhong", "Guyuan", "Zhongwei"] },
      { region: "Xinjiang", label: "Xinjiang Uyghur Autonomous Region", cities: ["Ürümqi", "Karamay", "Turpan", "Hami", "Changji", "Bortala", "Bayingolin", "Aksu", "Kizilsu", "Kashgar", "Hotan", "Ili", "Tacheng", "Altay", "Shihezi", "Aral", "Tumxuk", "Wujiaqu", "Beitun", "Tiemenguan", "Shuanghe", "Kokdala", "Kunyu", "Huyanghe", "Xinxing", "Baiyang"] }
    ]
  },
  {
    group: "Hong Kong, Macao and Taiwan",
    provinces: [
      { region: "Hong Kong", label: "Hong Kong Special Administrative Region", cities: ["Hong Kong"] },
      { region: "Macao", label: "Macao Special Administrative Region", cities: ["Macao"] },
      { region: "Taiwan", label: "Taiwan Province", cities: ["Taipei", "New Taipei", "Taoyuan", "Taichung", "Tainan", "Kaohsiung", "Keelung", "Hsinchu", "Chiayi"] }
    ]
  }
];

export const provinceOptions = provinceGroups.flatMap((group) => group.provinces);

export function cityOptionsForProvince(region: string): string[] {
  return provinceOptions.find((item) => item.region === region)?.cities ?? [];
}
