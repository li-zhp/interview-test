from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage
from langgraph.constants import END
from langgraph.graph import StateGraph, MessagesState

from prompt import PRODUCT2DEV, DEV2PRODUCT, PROMPT_PRODUCT_TO_DEV, PROMPT_CHECK_INTENT

load_dotenv()


class WorkflowState(MessagesState):
    result: object


def build_chat_model():
    return init_chat_model(
        "QwQ-32B",
        model_provider="openai",
        base_url="http://10.112.64.41:6030/v1",
        api_key="EMPTY",
        temperature=0,
        timeout=180
    )


def check_intent(state: WorkflowState):
    messages = [{"role": "system", "content": PROMPT_CHECK_INTENT}]
    response = build_chat_model().invoke(messages + [state["messages"][-1]])
    intent = response.content.split('think>')[-1]
    if PRODUCT2DEV in intent:
        return {'result': PRODUCT2DEV}
    else:
        return {'result': DEV2PRODUCT}


def translate_product_to_dev(state: WorkflowState):
    """将需求描述翻译为开发关注点"""

    messages = [{"role": "system", "content": PROMPT_PRODUCT_TO_DEV}]
    response = build_chat_model().invoke(messages + [state["messages"][-1]])
    result = response.content.split('think>')[-1]
    return {'result':result}

def translate_dev_to_product(state: WorkflowState):
    """将设计文档翻译为需求关注点"""

    messages = [{"role": "system", "content": PROMPT_PRODUCT_TO_DEV}]
    response = build_chat_model().invoke(messages + [state["messages"][-1]])
    result = response.content.split('think>')[-1]
    return {'result':result}


def route_step(state: WorkflowState):
    return state['result']


def build_translation_graph():
    # 构建状态图
    workflow = StateGraph(WorkflowState)

    # 添加节点
    workflow.add_node("check_intent", check_intent)
    workflow.add_node("translate_product_to_dev", translate_product_to_dev)
    workflow.add_node("translate_dev_to_product", translate_dev_to_product)

    # 设置边
    workflow.add_conditional_edges("check_intent", path=route_step, path_map={
        DEV2PRODUCT: "translate_dev_to_product",
        PRODUCT2DEV: "translate_product_to_dev"
    })
    workflow.add_edge("translate_product_to_dev", END)
    workflow.add_edge("translate_dev_to_product", END)

    # 设置入口点
    workflow.set_entry_point("check_intent")

    # 编译状态图
    return workflow.compile()


if __name__ == '__main__':
    user_input = '''
    产品需求文档（PRD）模板：智能学习助手
1. 文档修订记录
版本号 修订日期   修订人    修订内容
V1.0    2025-12-06 [姓名]   初稿发布
2. 文档说明
文档简介：本产品需求文档（PRD）旨在定义智能学习助手产品的功能、目标及收益，指导开发团队高效执行。文档面向产品经理、开发人员和业务分析师，确保对产品愿景和细节有统一理解。
专业术语：
用户留存率：衡量产品长期吸引力的关键指标，反映用户持续使用意愿。
转化率：用户从潜在客户转化为实际付费用户的比例，直接关联商业成功。
3. 需求背景和目标
需求背景：随着在线教育蓬勃发展，用户对个性化学习工具的需求显著增长。当前市场产品普遍存在功能单一、体验碎片化问题，导致用户学习效率低下。此背景源于广泛的市场调研和用户反馈，突显了整合智能工具以提升学习效果的迫切性。
需求目标：
用户侧：提供一站式学习解决方案，增强记忆效果和专注力，显著提升用户体验。
产品侧：通过优化功能设计，预计用户留存率提高20%，转化率提升15%，巩固市场竞争力。
商业侧：开辟新收入流，如高级功能订阅，预计年营收增长25%，同时降低客户获取成本。
4. 产品概述
产品流程：核心流程包括用户注册、兴趣选择、学习计划创建和专注力训练。业务流程图显示用户从登录到完成学习任务的闭环路径，强调易用性和效率。
功能列表及优先级：
模块  具体功能点  优先级
学习计划管理  个性化计划定制    高
专注力工具   实时注意力监测    中
数据分析    学习效果可视化    低
5. 需求详述
业务流程：用户通过兴趣标签进入学习环境，系统推荐适配内容并跟踪进度。例如，点击“记忆技巧”模块后，应用提供互动练习和反馈循环。
产品原型图：界面设计简洁直观，主屏突出学习计划入口，辅助工具如计时器集成在侧边栏。
界面交互说明：
示例：学习计划页面：要素包括目标设置、进度条和完成按钮。交互逻辑为点击“开始”后启动倒计时，超时自动暂停并提示休息。
数据说明：进度数据源自用户输入和系统日志，刷新条件为手动更新或定时同步。
特殊场景：网络异常时，应用提供离线模式，缓存数据待恢复后上传。
6. 产品收益
用户价值：通过智能工具减少学习时间30%，增加知识保留率，满足高效学习需求。
商业价值：预计首年降低运营成本10%，通过订阅模型实现可持续盈利。市场扩张潜力大，可吸引教育机构合作，增强品牌影响力。
7. 非功能需求
数据埋点：追踪用户行为（如模块使用频率），埋点时机为关键操作完成时，字段包括时间戳和事件类型。
兼容性需求：支持iOS和Android系统，适配手机和平板设备，确保跨平台一致性。
8. 风险评估
技术风险：集成AI算法可能遇到性能瓶颈，对策为分阶段测试和优化。
市场风险：竞争加剧导致用户流失，应对策略包括定期功能更新和用户调研。
9. 附录
原型图：附上界面草图，展示布局和交互元素。
专业术语表：详细定义文档中使用的技术词汇。
    '''
    graph = build_translation_graph()
    user_input = {"messages": [HumanMessage(content=user_input)]}
    result = graph.invoke(input=user_input)
    print(result)