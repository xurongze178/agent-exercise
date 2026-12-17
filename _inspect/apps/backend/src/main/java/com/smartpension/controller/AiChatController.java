package com.smartpension.controller;

import com.baomidou.mybatisplus.core.conditions.Wrapper;
import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.smartpension.pojo.AiChatRecord;
import com.smartpension.pojo.Result;
import com.smartpension.pojo.UserDTO;
import com.smartpension.service.IAiChatRecordService;
import com.smartpension.service.IAiChatService;
import com.smartpension.service.IFamilyBindingService;
import com.smartpension.utils.SseUtil;
import com.smartpension.utils.ThreadLocalUtil;
import java.io.IOException;
import java.util.Date;
import java.util.LinkedHashMap;
import java.util.Map;
import javax.annotation.Resource;
import javax.servlet.http.HttpServletResponse;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.MediaType;
import org.springframework.scheduling.concurrent.ThreadPoolTaskExecutor;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

@RestController
@RequestMapping(value={"/ai"})
public class AiChatController {
    @Autowired
    private IAiChatService aiChatService;
    @Autowired
    private IAiChatRecordService aiChatRecordService;
    @Autowired
    private IFamilyBindingService familyBindingService;
    @Resource(name = "aiStreamExecutor")
    private ThreadPoolTaskExecutor aiStreamExecutor;

    @PostMapping(value={"/chat"})
    public Result chat(@RequestParam(value="question") String question) {
        if (question == null || question.trim().isEmpty()) {
            return Result.error("400", "\u95ee\u9898\u4e0d\u80fd\u4e3a\u7a7a");
        }
        if (question.length() > 1000) {
            return Result.error("400", "\u95ee\u9898\u957f\u5ea6\u4e0d\u80fd\u8d85\u8fc71000\u4e2a\u5b57\u7b26");
        }
        UserDTO userDTO = (UserDTO)ThreadLocalUtil.get();
        String userType = userDTO == null ? "ELDER" : userDTO.getUserType();
        Result result = this.aiChatService.chat(question.trim(), userType);
        if (userDTO != null && "200".equals(result.getCode())) {
            AiChatRecord record = new AiChatRecord();
            record.setUserId(userDTO.getId());
            record.setQuestion(question.trim());
            record.setAnswer(result.getData() == null ? "" : result.getData().toString());
            record.setCreateTime(new Date());
            this.aiChatRecordService.save(record);
        }
        return result;
    }

    @PostMapping(value={"/chat/json"})
    public Result chatJson(@RequestBody ChatRequest request) {
        if (request == null || request.getQuestion() == null || request.getQuestion().trim().isEmpty()) {
            return Result.error("400", "\u95ee\u9898\u4e0d\u80fd\u4e3a\u7a7a");
        }
        if (request.getQuestion().length() > 1000) {
            return Result.error("400", "\u95ee\u9898\u957f\u5ea6\u4e0d\u80fd\u8d85\u8fc71000\u4e2a\u5b57\u7b26");
        }
        UserDTO userDTO = (UserDTO)ThreadLocalUtil.get();
        String userType = userDTO == null ? "ELDER" : userDTO.getUserType();
        Result result = this.aiChatService.chat(request.getQuestion().trim(), userType);
        if (userDTO != null && "200".equals(result.getCode())) {
            AiChatRecord record = new AiChatRecord();
            record.setUserId(userDTO.getId());
            record.setQuestion(request.getQuestion().trim());
            record.setAnswer(result.getData() == null ? "" : result.getData().toString());
            record.setCreateTime(new Date());
            this.aiChatRecordService.save(record);
        }
        return result;
    }

    @PostMapping(value={"/chat/stream"}, produces=MediaType.TEXT_EVENT_STREAM_VALUE)
    public SseEmitter chatStream(@RequestBody ChatRequest request, HttpServletResponse response) {
        if (request == null || request.getQuestion() == null || request.getQuestion().trim().isEmpty()) {
            throw new IllegalArgumentException("问题不能为空");
        }
        if (request.getQuestion().length() > 1000) {
            throw new IllegalArgumentException("问题长度不能超过1000个字符");
        }
        final String question = request.getQuestion().trim();
        final UserDTO userDTO = (UserDTO) ThreadLocalUtil.get();
        final String userType = userDTO == null ? "ELDER" : userDTO.getUserType();
        final SseEmitter emitter = SseUtil.createEmitter(response);

        this.aiStreamExecutor.execute(() -> {
            StringBuilder answer = new StringBuilder();
            try {
                SseUtil.start(emitter);
                this.aiChatService.streamChat(question, userType, delta -> {
                    try {
                        SseUtil.delta(emitter, delta);
                    } catch (IOException e) {
                        throw new RuntimeException("客户端连接已断开", e);
                    }
                    answer.append(delta);
                });
                if (answer.length() == 0) {
                    throw new IllegalStateException("AI未返回有效回答，请稍后重试");
                }
                Map<String, Object> done = new LinkedHashMap<>();
                if (userDTO != null) {
                    AiChatRecord record = new AiChatRecord();
                    record.setUserId(userDTO.getId());
                    record.setQuestion(question);
                    record.setAnswer(answer.toString());
                    record.setCreateTime(new Date());
                    this.aiChatRecordService.save(record);
                    done.put("recordId", record.getId());
                }
                done.put("answerLength", answer.length());
                SseUtil.done(emitter, done);
            } catch (Exception e) {
                try {
                    SseUtil.error(emitter, e.getMessage());
                } catch (Exception ignored) {
                    // The browser may already have closed the connection.
                }
            } finally {
                emitter.complete();
            }
        });
        return emitter;
    }
    @GetMapping(value={"/history/list"})
    public Result historyList(@RequestParam(value="userId", required=false) Long userId) {
        UserDTO userDTO = (UserDTO)ThreadLocalUtil.get();
        if (userDTO == null) {
            return Result.error("401", "\u8bf7\u5148\u767b\u5f55");
        }
        Long targetUserId = userId;
        boolean isChild = "CHILD".equalsIgnoreCase(userDTO.getUserType());
        if (targetUserId == null) {
            targetUserId = userDTO.getId();
        } else if (isChild) {
            QueryWrapper bindWrapper = new QueryWrapper();
            ((QueryWrapper)bindWrapper.eq((Object)"child_user_id", (Object)userDTO.getId())).eq((Object)"elder_user_id", (Object)targetUserId);
            if (this.familyBindingService.count((Wrapper)bindWrapper) <= 0L) {
                return Result.error("403", "\u53ea\u80fd\u67e5\u770b\u5df2\u7ed1\u5b9a\u4eb2\u4eba\u7684AI\u95ee\u7b54\u8bb0\u5f55");
            }
        } else if (!targetUserId.equals(userDTO.getId())) {
            return Result.error("403", "\u53ea\u80fd\u67e5\u770b\u672c\u4ebaAI\u95ee\u7b54\u8bb0\u5f55");
        }
        QueryWrapper wrapper = new QueryWrapper();
        ((QueryWrapper)wrapper.eq((Object)"user_id", (Object)targetUserId)).orderByDesc((Object)"create_time");
        return Result.success(this.aiChatRecordService.list((Wrapper)wrapper));
    }

    @DeleteMapping(value={"/history/{id}"})
    public Result deleteHistory(@PathVariable(value="id") Long id) {
        UserDTO userDTO = (UserDTO)ThreadLocalUtil.get();
        if (userDTO == null) {
            return Result.error("401", "\u8bf7\u5148\u767b\u5f55");
        }
        AiChatRecord record = (AiChatRecord)this.aiChatRecordService.getById(id);
        if (record == null) {
            return Result.error("404", "记录不存在");
        }
        if (!userDTO.getId().equals(record.getUserId())) {
            if (!"CHILD".equalsIgnoreCase(userDTO.getUserType())) {
                return Result.error("403", "只能删除本人AI问答记录");
            }
            QueryWrapper bindWrapper = new QueryWrapper();
            ((QueryWrapper)bindWrapper.eq((Object)"child_user_id", (Object)userDTO.getId())).eq((Object)"elder_user_id", (Object)record.getUserId());
            if (this.familyBindingService.count((Wrapper)bindWrapper) <= 0L) {
                return Result.error("403", "只能删除已绑定亲人的AI问答记录");
            }
        }
        boolean removed = this.aiChatRecordService.removeById(id);
        if (!removed) {
            return Result.error("500", "删除失败");
        }
        return Result.success("\u5220\u9664\u6210\u529f");
    }

    public static class ChatRequest {
        private String question;

        public String getQuestion() {
            return this.question;
        }

        public void setQuestion(String question) {
            this.question = question;
        }
    }
}

