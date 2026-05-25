# 同城跑腿 APP

一个完整的同城跑腿系统，包含用户端和骑手端，使用 UniApp + Vue3 前端和 Python FastAPI 后端开发。

## 项目结构

```
Same-city errands/
├── backend/                 # 后端项目
│   ├── main.py             # FastAPI 主入口
│   ├── config.py           # 配置文件
│   ├── database.py         # 数据库连接
│   ├── models.py           # 数据模型
│   ├── schemas.py          # Pydantic 模型
│   ├── auth.py             # JWT 认证工具
│   ├── pricing.py          # 计费算法
│   ├── dispatcher.py       # 抢单算法
│   ├── init_db.py          # 数据库初始化脚本
│   ├── requirements.txt    # Python 依赖
│   ├── .env                # 环境变量
│   └── routers/            # API 路由
│       ├── auth.py         # 认证接口
│       ├── addresses.py    # 地址管理接口
│       ├── orders.py       # 订单管理接口
│       ├── payments.py     # 支付管理接口
│       ├── riders.py       # 骑手管理接口
│       └── coupons.py      # 优惠券管理接口
└── frontend/               # 前端项目
    ├── App.vue             # 应用入口
    ├── main.js             # Vue 入口
    ├── manifest.json       # UniApp 配置
    ├── pages.json          # 页面配置
    ├── vite.config.js      # Vite 配置
    ├── package.json        # 依赖配置
    ├── pages/              # 页面组件
    │   ├── index/          # 首页
    │   ├── login/          # 登录页
    │   ├── register/       # 用户注册页
    │   ├── order/          # 订单相关页
    │   ├── address/        # 地址管理页
    │   ├── user/           # 用户中心页
    │   ├── rider/          # 骑手端页面
    │   └── payment/        # 支付页面
    ├── stores/             # Pinia 状态管理
    │   ├── user.js         # 用户状态
    │   └── order.js        # 订单状态
    └── common/             # 公共模块
        ├── utils/          # 工具函数
        └── styles/         # 全局样式
```

## 技术栈

### 后端
- **Python 3.9+**
- **FastAPI** - Web 框架
- **SQLAlchemy** - ORM
- **MySQL** - 数据库
- **JWT** - 认证

### 前端
- **UniApp** - 跨端框架
- **Vue3** - 前端框架
- **Vite** - 构建工具
- **Pinia** - 状态管理
- **uView Plus** - UI 组件库

## 核心功能

### 用户端
- 账号注册登录、个人信息维护
- 收货地址增删改查
- 四大业务入口：代买、代取件、代排队、同城点对点配送
- 智能计费：基础价 + 里程费 + 重量费 + 夜间/雨天加急溢价
- 在线支付、优惠券抵扣、余额消费
- 实时地图定位，追踪骑手行驶轨迹
- 订单多状态分类查询，支持取消、评价打分
- 个人钱包、充值提现、消费账单记录

### 骑手端
- 骑手实名认证入驻、资料后台审核
- 在线/离线接单状态切换
- 系统智能派单 + 手动抢单双模式
- 实时上报自身定位
- 接单、取件拍照核验、配送送达全流程操作
- 订单收益明细，日月收入统计、余额提现对账

### 后端核心算法
- **计费算法** (`pricing.py`)
  - 基础价：根据服务类型设定
  - 里程费：2公里内免费，超出按每公里计费
  - 重量费：5公斤内免费，超出按每公斤计费
  - 夜间溢价：22:00-06:00 加价30%
  - 天气溢价：雨天加价20%
  - 加急费：加急订单加价30%
  - 平台费：每单收取20%平台费

- **抢单算法** (`dispatcher.py`)
  - 基于距离、评分、当前订单数、准时率综合评分
  - 5公里范围内骑手可抢单
  - 评分低于3.5分的骑手不可接单
  - 同时接单上限3单
  - 自动推荐最优骑手

## 快速开始

### 后端部署

1. 安装依赖
```bash
cd backend
pip install -r requirements.txt
```

2. 配置数据库
- 安装 MySQL 并创建数据库 `errands_db`
- 修改 `.env` 文件中的数据库连接信息

3. 初始化数据库
```bash
python init_db.py
```

4. 启动服务
```bash
python main.py
```

服务将运行在 `http://localhost:8000`

### 前端部署

1. 安装依赖
```bash
cd frontend
npm install
```

2. 开发模式运行
```bash
npm run dev:h5
```

3. 构建生产版本
```bash
npm run build:h5
```

## 测试账号

| 角色 | 手机号 | 密码 |
|------|--------|------|
| 用户 | 13900000000 | 123456 |
| 骑手 | 13700000000 | 123456 |
| 管理员 | 13800000000 | 123456 |

## API 文档

启动后端服务后，访问 `http://localhost:8000/docs` 查看完整的 API 文档。

## UI 设计

- 主色调：清爽蓝色 (#1E90FF) 和橙色 (#FF8C00)
- 用户端：蓝色主题
- 骑手端：橙色主题
- 商务便民风格，页面层级分明
- 适配不同手机尺寸

## 许可证

MIT License
