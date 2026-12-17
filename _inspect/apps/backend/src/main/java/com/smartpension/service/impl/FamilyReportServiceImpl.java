package com.smartpension.service.impl;

import com.baomidou.mybatisplus.core.conditions.Wrapper;
import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.smartpension.exception.ForbiddenException;
import com.smartpension.pojo.AiChatRecord;
import com.smartpension.pojo.FamilyBinding;
import com.smartpension.pojo.MriRecord;
import com.smartpension.pojo.Result;
import com.smartpension.pojo.User;
import com.smartpension.pojo.UserDTO;
import com.smartpension.service.IAiChatRecordService;
import com.smartpension.service.IFamilyBindingService;
import com.smartpension.service.IFamilyReportService;
import com.smartpension.service.IMriRecordService;
import com.smartpension.service.IUserService;
import com.smartpension.utils.DashScopeApiUtil;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

@Service
public class FamilyReportServiceImpl implements IFamilyReportService {
    private static final String REPORT_PROMPT = "你是“乐龄伴”子女端专属的老年人健康老龄化报告助手。请根据系统提供的一位老人历史记录，为子女生成客观、温暖、易懂的中文健康老龄化报告。\n\n数据使用优先级：\n1. MRI分析记录是主要依据。请按时间比较不同记录的总体判断、记忆区、脑内液体空间和大脑内部线路，分析是否稳定、改善或存在加重趋势。\n2. AI问答记录是次要补充。只提炼老人反复询问或有持续关注的问题，不能把AI问答当成医学诊断。\n\n必须遵守：\n- 只能使用提供的记录，不得编造检查结果、症状、设备数据或医学结论。\n- 不替代医生诊断，不制造恐慌，不承诺治愈；出现明显异常或持续加重时，建议及时带老人就医。\n- 如果MRI记录很少或没有，必须明确说明趋势判断受限。\n- 语言要通俗、温和，适合子女阅读后向老人解释。\n- 推荐功能时必须说明准确入口：MRI脑健康分析和健康数据在首页；记忆力测试、日间日程、拼图游戏在首页；心理咨询、文化娱乐、送餐服务、医疗护理等服务在底部“服务”页；告警中心、智能药盒、设备管理在首页。\n\n请严格按以下格式输出，不使用Markdown表格或代码块：\n【报告对象】\n【数据概况】\n【MRI历史趋势】\n【脑健康与老龄化判断】\n【AI问答补充关注点】\n【给子女的建议】\n【推荐使用的功能】\n（推荐1-4项，并逐项写明在哪里使用）";

    @Autowired
    private IFamilyBindingService familyBindingService;
    @Autowired
    private IUserService userService;
    @Autowired
    private IMriRecordService mriRecordService;
    @Autowired
    private IAiChatRecordService aiChatRecordService;
    @Autowired
    private DashScopeApiUtil dashScopeApiUtil;

    @Override
    public Result generate(UserDTO currentUser, Long elderUserId) {
        if (currentUser == null) {
            return Result.error("401", "请先登录");
        }
        if (!"CHILD".equalsIgnoreCase(currentUser.getUserType())) {
            return Result.error("403", "该功能仅子女端可用");
        }

        QueryWrapper<FamilyBinding> bindWrapper = new QueryWrapper<>();
        bindWrapper.eq("child_user_id", currentUser.getId()).eq("elder_user_id", elderUserId);
        if (this.familyBindingService.count((Wrapper<FamilyBinding>)bindWrapper) <= 0L) {
            return Result.error("403", "只能为已绑定的亲人生成报告");
        }

        QueryWrapper<MriRecord> mriWrapper = new QueryWrapper<>();
        mriWrapper.eq("user_id", elderUserId).orderByDesc("create_time").last("limit 10");
        List<MriRecord> mriRecords = this.mriRecordService.list((Wrapper<MriRecord>)mriWrapper);

        QueryWrapper<AiChatRecord> chatWrapper = new QueryWrapper<>();
        chatWrapper.eq("user_id", elderUserId).orderByDesc("create_time").last("limit 15");
        List<AiChatRecord> chatRecords = this.aiChatRecordService.list((Wrapper<AiChatRecord>)chatWrapper);

        if (mriRecords.isEmpty() && chatRecords.isEmpty()) {
            return Result.error("404", "该亲人暂无MRI分析或AI问答记录，暂时无法生成报告");
        }

        User elder = (User)this.userService.getById(elderUserId);
        String elderName = elder == null || this.isBlank(elder.getNickname()) ? "该亲人" : elder.getNickname();
        String prompt = this.buildPrompt(elderName, mriRecords, chatRecords);

        try {
            String report = this.dashScopeApiUtil.chat(prompt);
            if (this.isBlank(report)) {
                return Result.error("500", "AI未返回有效报告，请稍后重试");
            }
            Map<String, Object> data = new LinkedHashMap<>();
            data.put("report", report);
            data.put("mriCount", mriRecords.size());
            data.put("chatCount", chatRecords.size());
            data.put("generatedAt", new SimpleDateFormat("yyyy-MM-dd HH:mm:ss").format(new Date()));
            return Result.success(data);
        } catch (Exception e) {
            return Result.error("500", "报告生成失败，请稍后重试");
        }
    }

    private String buildPrompt(String elderName, List<MriRecord> mriRecords, List<AiChatRecord> chatRecords) {
        SimpleDateFormat formatter = new SimpleDateFormat("yyyy-MM-dd HH:mm");
        StringBuilder prompt = new StringBuilder(REPORT_PROMPT);
        prompt.append("\n\n【老人信息】\n姓名：").append(elderName);

        prompt.append("\n\n【MRI分析历史：按时间从早到晚，主要依据】\n");
        if (mriRecords.isEmpty()) {
            prompt.append("无MRI分析记录。\n");
        } else {
            for (int i = mriRecords.size() - 1; i >= 0; i--) {
                MriRecord record = mriRecords.get(i);
                prompt.append("记录时间：").append(record.getCreateTime() == null ? "未知" : formatter.format(record.getCreateTime())).append("\n");
                prompt.append("分析结果：").append(this.limitText(record.getAnalysisResult(), 2200)).append("\n\n");
            }
        }

        prompt.append("【AI问答记录：按时间从早到晚，次要补充】\n");
        if (chatRecords.isEmpty()) {
            prompt.append("无AI问答记录。\n");
        } else {
            for (int i = chatRecords.size() - 1; i >= 0; i--) {
                AiChatRecord record = chatRecords.get(i);
                prompt.append("记录时间：").append(record.getCreateTime() == null ? "未知" : formatter.format(record.getCreateTime())).append("\n");
                prompt.append("问题：").append(this.limitText(record.getQuestion(), 300)).append("\n");
                prompt.append("回答：").append(this.limitText(record.getAnswer(), 900)).append("\n\n");
            }
        }

        prompt.append("请现在生成报告。");
        return prompt.toString();
    }

    private String limitText(String value, int maxLength) {
        if (value == null) return "无";
        String text = value.trim();
        if (text.length() <= maxLength) return text;
        return text.substring(0, maxLength) + "……";
    }

    private boolean isBlank(String value) {
        return value == null || value.trim().isEmpty();
    }
    @Override
    public void streamGenerate(UserDTO currentUser, Long elderUserId, Consumer<String> onDelta, Map<String, Object> metadata) {
        if (currentUser == null) {
            throw new IllegalArgumentException("请先登录");
        }
        if (!"CHILD".equalsIgnoreCase(currentUser.getUserType())) {
            throw new ForbiddenException("该功能仅子女端可用");
        }

        QueryWrapper<FamilyBinding> bindWrapper = new QueryWrapper<>();
        bindWrapper.eq("child_user_id", currentUser.getId()).eq("elder_user_id", elderUserId);
        if (this.familyBindingService.count((Wrapper<FamilyBinding>) bindWrapper) <= 0L) {
            throw new ForbiddenException("只能为已绑定的亲人生成报告");
        }

        QueryWrapper<MriRecord> mriWrapper = new QueryWrapper<>();
        mriWrapper.eq("user_id", elderUserId).orderByDesc("create_time").last("limit 10");
        List<MriRecord> mriRecords = this.mriRecordService.list((Wrapper<MriRecord>) mriWrapper);

        QueryWrapper<AiChatRecord> chatWrapper = new QueryWrapper<>();
        chatWrapper.eq("user_id", elderUserId).orderByDesc("create_time").last("limit 15");
        List<AiChatRecord> chatRecords = this.aiChatRecordService.list((Wrapper<AiChatRecord>) chatWrapper);

        if (mriRecords.isEmpty() && chatRecords.isEmpty()) {
            throw new IllegalArgumentException("该亲人暂无MRI分析或AI问答记录，暂时无法生成报告");
        }

        User elder = (User) this.userService.getById(elderUserId);
        String elderName = elder == null || this.isBlank(elder.getNickname()) ? "该亲人" : elder.getNickname();
        String prompt = this.buildPrompt(elderName, mriRecords, chatRecords);

        metadata.put("mriCount", mriRecords.size());
        metadata.put("chatCount", chatRecords.size());
        metadata.put("elderName", elderName);
        String report = this.dashScopeApiUtil.streamChat(prompt, onDelta);
        if (this.isBlank(report)) {
            throw new IllegalStateException("AI未返回有效报告，请稍后重试");
        }
        metadata.put("generatedAt", new SimpleDateFormat("yyyy-MM-dd HH:mm:ss").format(new Date()));
    }
}
