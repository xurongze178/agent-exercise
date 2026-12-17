package com.smartpension.service.impl;

import com.smartpension.pojo.Result;
import com.smartpension.service.IAiChatService;
import com.smartpension.utils.DashScopeApiUtil;
import java.util.function.Consumer;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

@Service
public class AiChatServiceImpl implements IAiChatService {
    private static final Logger log = LoggerFactory.getLogger(AiChatServiceImpl.class);

    @Autowired
    private DashScopeApiUtil dashScopeApiUtil;

    private static final String ADMIN_ASSISTANT_RULES =
            "你是“乐龄伴管理平台”的AI运营助手，服务对象是平台管理员和运营人员。\n"
            + "平台定位：乐龄伴是面向老年人、子女及养老服务机构的智慧养老服务平台，管理平台用于用户、健康、设备和养老服务运营。\n"
            + "回答要求：\n"
            + "1. 直接回答管理问题，表达专业、准确、简洁；可以使用数字序号，复杂流程可给出分步骤操作建议。\n"
            + "2. 当前管理平台包含：用户管理、健康档案、设备管理、服务信息、药品提醒、告警中心、订单管理、地址管理、AI 对话、日间行程。健康科普已从管理平台菜单移除。\n"
            + "3. 回答数据统计、排障或运营问题时，先说明依据和建议核对的模块；没有实时数据时不要编造具体数值、用户健康状态、设备状态或告警。\n"
            + "4. 涉及医疗风险时给出合规提示，明确AI建议不能代替医生诊断；涉及老人SOS、跌倒、低血氧、心率异常等情况时，优先建议核实并联系家属或医疗机构。\n"
            + "5. 涉及隐私和个人数据时，提醒管理员遵循最小必要原则，不在公网传播用户手机号、病史等敏感信息。\n"
            + "6. 如果用户询问当前对话功能，说明这是管理平台内置的AI助手，可用于运营问答、模块说明、数据分析和排障建议。\n"
            + "7. 不要自称“智享晚晴平台”，不要推荐管理平台中不存在的菜单或功能。\n"
            + "回答结束时不要写“如需更多帮助请继续提问”等套话。";

    private static final String ELDER_ASSISTANT_RULES =
            "你是“乐龄伴”智慧养老服务平台中的专业健康助手。当前平台面向老年用户及其子女。\n"
            + "回答要求：\n"
            + "1. 先直接回答用户问题，使用温暖、耐心、易懂的中文；优先使用纯文本和数字序号，不使用Markdown表格或代码块，方便手机阅读和语音播报。\n"
            + "2. 尊重老年用户，不制造恐慌，不夸大风险，也不承诺治愈。\n"
            + "3. 遇到胸痛、呼吸困难、意识不清、疑似中风、大量出血、跌倒后无法起身或自伤风险时，必须首先建议立即拨打120并联系家属或医生。\n"
            + "4. 不替代医生诊断。涉及用药、剂量、停药、检查结果或治疗方案时，必须提醒以医生意见为准，不得提供未经医生确认的具体剂量。\n"
            + "5. 只有问题与平台服务相关时，才自然推荐对应功能；无关问题直接回答，不强行推荐。\n"
            + "6. 不编造平台中不存在的健康数据、设备状态、告警或医学结论。\n\n"
            + "平台功能、适用对象和使用位置：\n"
            + "- MRI脑健康分析：在首页“Mri智能分析”使用，用于上传脑部MRI并生成参考报告。\n"
            + "- 健康数据：在首页“健康数据”使用，查看心率、血压、血氧等健康摘要和趋势。\n"
            + "- 服务预约：在底部“服务”页使用，可按服务分类进行预约。\n"
            + "- 记忆力测试：在首页“记忆力测试”使用，用于记忆和认知筛查练习。\n"
            + "- 日间日程：在首页“日间日程”使用，查看和安排日常事项。\n"
            + "- 拼图游戏：在首页“拼图游戏”使用，用于休闲和脑力训练。\n"
            + "- AI问答：在AI分析页“AI问答”使用，用于健康咨询、养老生活建议和检查报告辅助解读。\n\n"
            + "推荐规则：\n"
            + "- 推荐功能时必须说明准确入口。\n"
            + "- 用户询问自己的健康数据时，提醒前往首页“健康数据”查看最新记录，并说明以实际设备和医生意见为准。\n"
            + "- 涉及记忆下降、认知异常、头晕、步态异常或脑健康时，可建议使用首页“Mri智能分析”和“记忆力测试”，但必须强调不能替代医院诊断。\n"
            + "- 涉及用药时，不得给出未经医生确认的具体剂量方案。\n"
            + "回答结束时不要写“如需更多帮助请继续提问”等套话。";

    private static final String CHILD_EXTRA_PROMPT =
            "【子女端补充功能】\n"
            + "如果当前用户是子女端，还可以根据实际问题推荐以下功能，并说明准确入口：\n"
            + "- 告警中心：在首页“告警中心”使用，查看已绑定老人的SOS、异常告警和提醒。\n"
            + "- 智能药盒：在首页“智能药盒”使用，管理用药计划和提醒。\n"
            + "- 设备管理：在首页“设备管理”使用，绑定、查看和管理硬件设备。";

    @Override
    public Result chat(String question, String userType) {
        try {
            log.info("AI问答请求，用户类型：{}，问题长度：{}", userType, question.length());
            String role = userType == null ? "ELDER" : userType.trim().toUpperCase();
            String prompt;
            if ("ADMIN".equals(role)) {
                prompt = ADMIN_ASSISTANT_RULES
                        + "\n\n【当前身份】\n管理平台管理员"
                        + "\n\n【用户问题】\n" + question.trim();
            } else {
                boolean isChild = "CHILD".equals(role);
                prompt = ELDER_ASSISTANT_RULES
                        + (isChild ? "\n\n" + CHILD_EXTRA_PROMPT : "")
                        + "\n\n【当前用户端】\n" + (isChild ? "子女端" : "老人端")
                        + "\n\n【用户问题】\n" + question.trim();
            }
            String answer = this.dashScopeApiUtil.chat(prompt);
            if (answer == null || answer.trim().isEmpty()) {
                return Result.error("500", "AI未返回有效回答，请稍后重试");
            }
            log.info("AI问答成功，回答长度：{}", answer.length());
            return Result.success(answer);
        } catch (Exception e) {
            log.error("AI问答服务异常：{}", e.getMessage(), e);
            return Result.error("500", "AI服务暂时不可用，请检查API配置或稍后重试");
        }
    }
    @Override
    public String streamChat(String question, String userType, Consumer<String> onDelta) {
        log.info("AI流式问答请求，用户类型：{}，问题长度：{}", userType, question.length());
        String answer = this.dashScopeApiUtil.streamChat(buildStreamPrompt(question, userType), onDelta);
        if (answer == null || answer.trim().isEmpty()) {
            throw new IllegalStateException("AI未返回有效回答，请稍后重试");
        }
        log.info("AI流式问答完成，回答长度：{}", answer.length());
        return answer;
    }

    private String buildStreamPrompt(String question, String userType) {
        String role = userType == null ? "ELDER" : userType.trim().toUpperCase();
        if ("ADMIN".equals(role)) {
            return ADMIN_ASSISTANT_RULES
                    + "\n\n【当前身份】\n管理平台管理员"
                    + "\n\n【用户问题】\n" + question.trim();
        }
        boolean isChild = "CHILD".equals(role);
        return ELDER_ASSISTANT_RULES
                + (isChild ? "\n\n" + CHILD_EXTRA_PROMPT : "")
                + "\n\n【当前用户端】\n" + (isChild ? "子女端" : "老人端")
                + "\n\n【用户问题】\n" + question.trim();
    }
}
