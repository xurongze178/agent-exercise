package com.smartpension.controller;

import java.util.Map;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpMethod;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.util.MultiValueMap;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestTemplate;

@RestController
@RequestMapping(value={"/ai/proxy"})
public class AiProxyController {
    private final RestTemplate restTemplate = new RestTemplate();
    @Value(value="${ai.spark.api-key:}")
    private String sparkApiKey;
    @Value(value="${ai.spark.url:https://spark-api-open.xf-yun.com/v1/chat/completions}")
    private String sparkUrl;
    @Value(value="${ai.coze.api-key:}")
    private String cozeApiKey;
    @Value(value="${ai.coze.url:https://api.coze.cn/v1/workflow/run}")
    private String cozeUrl;

    @PostMapping(value={"/spark"})
    public ResponseEntity<String> spark(@RequestBody Map<String, Object> body) {
        return this.forward(this.sparkUrl, this.sparkApiKey, body);
    }

    @PostMapping(value={"/coze"})
    public ResponseEntity<String> coze(@RequestBody Map<String, Object> body) {
        return this.forward(this.cozeUrl, this.cozeApiKey, body);
    }

    private ResponseEntity<String> forward(String url, String apiKey, Map<String, Object> body) {
        if (this.isBlank(apiKey)) {
            throw new IllegalStateException("\u670d\u52a1\u7aef\u672a\u914d\u7f6e\u5bf9\u5e94 AI API Key");
        }
        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.APPLICATION_JSON);
        headers.setBearerAuth(apiKey);
        ResponseEntity upstream = this.restTemplate.exchange(url, HttpMethod.POST, new HttpEntity(body, (MultiValueMap)headers), String.class, new Object[0]);
        HttpHeaders responseHeaders = new HttpHeaders();
        MediaType contentType = upstream.getHeaders().getContentType();
        responseHeaders.setContentType(contentType == null ? MediaType.APPLICATION_JSON : contentType);
        return new ResponseEntity((Object)((String)upstream.getBody()), (MultiValueMap)responseHeaders, upstream.getStatusCode());
    }

    private boolean isBlank(String value) {
        return value == null || value.trim().isEmpty();
    }
}

