# 1.项目结构
```
interview-test/
│
├── api/                        # API接口层
│   ├── main.py                 # FastAPI应用入口，创建应用实例并配置中间件
│   └── controller/             # 控制器目录
│       └── chat_controller.py  # 处理聊天/翻译相关的HTTP请求和响应
│
├── application/                # 应用逻辑层
│   ├── prompt.py               # 提示词模板和提示工程相关配置
│   └── translation_app.py      # 核心翻译逻辑，包含状态机和翻译流程控制
│
├── handler/                    # 事件处理器
│   └── event_handler.py        # 处理流式事件，格式化输出
│
├── README.md                   # 项目说明文档，包含安装、配置和运行指南
└── test.html                   # 前端测试页面，用于测试API接口
```

# 1.配置模型参数
修改 application/translation_app.py中的 build_chat_model方法，设置您的模型参数：
```python
def build_chat_model():
    return init_chat_model(
        "QwQ-32B",  # 模型名称
        model_provider="openai",
        base_url="http://your-model-api-endpoint/v1",  # 替换为您的模型API地址
        api_key="YOUR_API_KEY",  # 替换为您的API密钥
        temperature=0,  # 控制生成文本的随机性
        timeout=180  # 超时时间(秒)
    )
```

# 2.启动后端服务
```bash
# 启动FastAPI服务
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

# 3.访问web页面
- 浏览器中打开test.html文件
- 输入产品需求或者设计文档内容
- 点击开始翻译
- 等待翻译完成，翻译结果会显示在页面上
