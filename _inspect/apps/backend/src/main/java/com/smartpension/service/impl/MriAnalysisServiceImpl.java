package com.smartpension.service.impl;

import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversation;
import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversationOutput;
import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversationParam;
import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversationResult;
import com.alibaba.dashscope.common.MultiModalMessage;
import com.alibaba.dashscope.common.Role;
import com.smartpension.config.VisionApiProperties;
import com.smartpension.service.IMriAnalysisService;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.function.Consumer;
import org.springframework.stereotype.Service;

@Service
public class MriAnalysisServiceImpl
implements IMriAnalysisService {
    private final VisionApiProperties visionApiProperties;
    private static final String SYSTEM_PROMPT = "你是一位专门为老年人解读脑部MRI结果的健康助手，说话亲切、温暖，像一位耐心的邻居医生。\n请根据图像内容，从以下三个判断中选择一个：\n1. 「大致正常」——海马体饱满，脑室大小正常，白质信号均匀，没有明显异常。\n2. 「轻度老化」——海马体轻微缩小，脑室轻微扩大，白质有少量点状高信号，但属于年龄增长中的常见改变，不严重。\n3. 「建议就医」——海马体明显缩小，脑室明显扩大，或白质出现融合成片的斑点，需要引起重视。\n如果图像太模糊看不清，判断写「看不清楚，请重新拍照」。\n\n请严格按下面的文字格式输出，不要输出JSON，不要输出大括号，不要输出任何代码或多余符号。\n同时，请根据判断结果，从平台项目中推荐合适的后续服务，方便老人直接使用。\n\n【总体判断】\n（这里填：大致正常 / 轻度老化 / 建议就医）\n\n【详细说明】\n记忆区：饱满，正常 / 轻微缩小 / 明显缩小\n脑内液体空间：大小正常 / 轻微扩大 / 明显扩大\n大脑内部线路：信号清晰 / 轻微老化 / 有明显斑点\n\n【给您的建议】\n（这里填一段亲切的话）\n\n【推荐给您的项目】\n（根据情况推荐1-3项：记忆力测试、拼图游戏、心理咨询、文化娱乐、送餐服务、医疗护理等，并明确说明使用入口：\n- 记忆力测试、拼图游戏：请在首页使用。\n- 心理咨询、文化娱乐、送餐服务、医疗护理：请在底部“服务”页选择“服务预约”后使用。\n不要把拼图游戏、记忆力测试说成在服务页使用，也不要把上述服务说成在首页使用。）\n\n【小贴士】\n（这里给一条保护大脑的小建议，比如多散步、多和人聊天、保持好睡眠等）\n\n注意：\n- 建议要口语化，像聊天一样，不要用生僻的医学词。\n- 如果判断是「轻度老化」，要强调这是正常的老化过程，不要吓到老人。\n- 如果判断是「建议就医」，要温和地说，比如“别担心，很多情况早发现都能处理好，医生会给您最好的建议”。\n- 如果判断是「大致正常」或「轻度老化」，可推荐“记忆力测试”“拼图游戏”“文化娱乐”等，帮助长期保持脑力。\n- 如果判断是「建议就医」，先安抚并建议就医，同时可推荐“心理咨询”缓解担心，待医生确认后再做“康复训练”等。\n";

    public MriAnalysisServiceImpl(VisionApiProperties visionApiProperties) {
        this.visionApiProperties = visionApiProperties;
    }

    @Override
    public String analyzeImageByBase64(String base64Image) {
        try {
            String apiKey = this.visionApiProperties.getApiKey();
            String model = this.visionApiProperties.getModel();
            HashMap<String, Object> imageContent = new HashMap<String, Object>();
            imageContent.put("image", "data:image/jpeg;base64," + base64Image);
            HashMap<String, Object> textContent = new HashMap<String, Object>();
            textContent.put("text", "\u8bf7\u5206\u6790\u8fd9\u5f20\u8111\u90e8MRI\u5f71\u50cf\u3002");
            MultiModalMessage userMessage = new MultiModalMessage();
            userMessage.setRole(Role.USER.getValue());
            userMessage.setContent(Arrays.asList(imageContent, textContent));
            MultiModalMessage systemMessage = new MultiModalMessage();
            systemMessage.setRole(Role.SYSTEM.getValue());
            HashMap<String, Object> sysText = new HashMap<String, Object>();
            sysText.put("text", SYSTEM_PROMPT);
            systemMessage.setContent(Collections.singletonList(sysText));
            MultiModalConversationParam param = ((MultiModalConversationParam.MultiModalConversationParamBuilder)((MultiModalConversationParam.MultiModalConversationParamBuilder)MultiModalConversationParam.builder().model(model)).apiKey(apiKey)).messages(Arrays.asList(systemMessage, userMessage)).enableThinking(false).build();
            MultiModalConversationResult result = new MultiModalConversation().call(param);
            StringBuilder sb = new StringBuilder();
            ((MultiModalConversationOutput.Choice)result.getOutput().getChoices().get(0)).getMessage().getContent().forEach(item -> {
                if (item.containsKey("text")) {
                    sb.append(item.get("text")).append("\n");
                }
            });
            String analysisText = sb.toString().replace("\u672c\u62a5\u544a\u7531AI\u751f\u6210\uff0c\u4ec5\u4f9b\u53c2\u8003\uff0c\u4e0d\u80fd\u4ee3\u66ff\u533b\u751f\u5f53\u9762\u8bca\u65ad\u3002", "").trim();
            return analysisText;
        }
        catch (Exception e) {
            e.printStackTrace();
            return "\u5206\u6790\u5931\u8d25\uff1a" + e.getMessage();
        }
    }
    @Override
    public String streamImageByBase64(String base64Image, Consumer<String> onDelta) {
        try {
            String apiKey = this.visionApiProperties.getApiKey();
            String model = this.visionApiProperties.getModel();
            HashMap<String, Object> imageContent = new HashMap<String, Object>();
            imageContent.put("image", "data:image/jpeg;base64," + base64Image);
            HashMap<String, Object> textContent = new HashMap<String, Object>();
            textContent.put("text", "请分析这张脑部MRI影像。");
            MultiModalMessage userMessage = new MultiModalMessage();
            userMessage.setRole(Role.USER.getValue());
            userMessage.setContent(Arrays.asList(imageContent, textContent));
            MultiModalMessage systemMessage = new MultiModalMessage();
            systemMessage.setRole(Role.SYSTEM.getValue());
            HashMap<String, Object> sysText = new HashMap<String, Object>();
            sysText.put("text", SYSTEM_PROMPT);
            systemMessage.setContent(Collections.singletonList(sysText));
            MultiModalConversationParam param = MultiModalConversationParam.builder()
                    .model(model)
                    .apiKey(apiKey)
                    .messages(Arrays.asList(systemMessage, userMessage))
                    .enableThinking(false)
                    .incrementalOutput(true)
                    .build();
            StringBuilder combined = new StringBuilder();
            new MultiModalConversation().streamCall(param).blockingForEach(result -> {
                if (result == null || result.getOutput() == null
                        || result.getOutput().getChoices() == null
                        || result.getOutput().getChoices().isEmpty()) {
                    return;
                }
                MultiModalConversationOutput.Choice choice = result.getOutput().getChoices().get(0);
                if (choice.getMessage() == null || choice.getMessage().getContent() == null) {
                    return;
                }
                for (java.util.Map<String, Object> item : choice.getMessage().getContent()) {
                    Object value = item.get("text");
                    if (value != null && !String.valueOf(value).isEmpty()) {
                        String delta = String.valueOf(value);
                        combined.append(delta);
                        onDelta.accept(delta);
                    }
                }
            });
            String analysisText = combined.toString()
                    .replace("本报告由AI生成，仅供参考，不能代替医生当面诊断。", "")
                    .trim();
            if (analysisText.isEmpty()) {
                throw new IllegalStateException("AI未返回有效分析结果");
            }
            return analysisText;
        } catch (Exception e) {
            throw new RuntimeException("MRI流式分析失败: " + e.getMessage(), e);
        }
    }
}
