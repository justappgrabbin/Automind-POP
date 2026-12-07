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
    group: "Frequently used",
    provinces: [
      { region: "Beijing", label: "Beijing Municipality", cities: ["Beijing"] },
      { region: "Shanghai", label: "Shanghai Municipality", cities: ["Shanghai"] },
      { region: "Guangdong", label: "Guangdong Province", cities: ["Guangzhou", "Shenzhen", "Zhuhai", "Shantou", "Foshan", "Shaoguan", "Zhanjiang", "Zhaoqing", "Jiangmen", "Maoming", "Huizhou", "Meizhou", "Shanwei", "Heyuan", "Yangjiang", "Qingyuan", "Dongguan", "Zhongshan", "Chaozhou", "Jieyang", "Yunfu"] },
      { region: "Zhejiang", label: "Zhejiang Province", cities: ["Hangzhou", "Ningbo", "Wenzhou", "Jiaxing", "Huzhou", "Shaoxing", "Jinhua", "Quzhou", "Zhoushan", "Taizhou", "Lishui"] },
      { region: "Jiangsu", label: "Jiangsu Province", cities: ["Nanjing", "Wuxi", "Xuzhou", "Changzhou", "Suzhou", "Nantong", "Lianyungang", "Huai’an", "Yancheng", "Yangzhou", "Zhenjiang", "Taizhou", "Suqian"] },
      { region: "Sichuan", label: "Sichuan Province", cities: ["Chengdu", "Zigong", "Panzhihua", "Luzhou", "Deyang", "Mianyang", "Guangyuan", "Suining", "Neijiang", "Leshan", "Nanchong", "Meishan", "Yibin", "Guang’an", "Dazhou", "Ya’an", "Bazhong", "Ziyang", "Aba", "Garze", "Liangshan"] }
    ]
  },
  {
    group: "North China",
    provinces: [
      { region: "Tianjin", label: "Tianjin Municipality", cities: ["Tianjin"] },
      { region: "Hebei", label: "Hebei Province", cities: ["Shijiazhuang", "Tangshan", "Qinhuangdao", "Handan", "Xingtai", "Baoding", "Zhangjiakou", "Chengde", "Cangzhou", "Langfang", "Hengshui"] },
      { region: "Shanxi", label: "Shanxi Province", cities: ["Taiyuan", "Datong", "Yangquan", "Changzhi", "Jincheng", "Shuozhou", "Jinzhong", "Yuncheng", "Xinzhou", "Linfen", "Lüliang"] },
      { region: "Inner Mongolia", label: "Inner Mongolia Autonomous Region", cities: ["Hohhot", "Baotou", "Wuhai", "Chifeng", "Tongliao", "Ordos", "Hulunbuir", "Bayannur", "Ulanqab", "Hinggan League", "Xilingol League", "Alxa League"] }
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
