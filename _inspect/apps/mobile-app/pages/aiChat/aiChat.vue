<template>
  <view class="chat-page" :class="{ 'child-theme': isChildTheme }">
    <scroll-view
      class="message-scroll"
      scroll-y
      :scroll-top="scrollTop"
      :scroll-with-animation="false"
      :show-scrollbar="false"
    >
      <view class="message-list">
        <view
          v-for="item in messages"
          :key="item.id"
          class="message-row"
          :class="item.role === 'user' ? 'message-row-user' : 'message-row-ai'"
        >
          <image class="avatar" :src="item.role === 'user' ? '/static/avatar.png' : '/static/logo.png'" mode="aspectFill" />
          <view class="bubble" :class="item.role === 'user' ? 'bubble-user' : 'bubble-ai'">
            <text v-if="item.content" class="message-text" user-select>{{ item.content }}</text>
            <text v-else-if="item.thinking" class="thinking-text">AI正在思考中...</text>
            <text v-if="item.role === 'ai' && item.streaming && item.content" class="stream-cursor">▍</text>
            <voice-button
              v-if="item.role === 'ai' && item.voiceReady && item.voiceText"
              :text="item.voiceText"
              :auto-play="!!item.autoSpeak"
              compact
            />
          </view>
        </view>
      </view>
    </scroll-view>

    <view class="composer">
      <input
        class="composer-input"
        v-model="input"
        :adjust-position="false"
        confirm-type="send"
        placeholder="请输入您想咨询的问题"
        placeholder-style="color:#9a9a9a;font-size:32rpx;"
        :disabled="loading"
        @confirm="send"
      />
      <button class="send-button" :class="{ disabled: loading || !input.trim() }" :disabled="loading || !input.trim()" @tap="send">
        {{ loading ? '回复中' : '发送' }}
      </button>
    </view>
  </view>
</template>

<script>
import { streamSse } from '@/utils/sse.js'
import { createTypewriter } from '@/utils/typewriter.js'
import voiceButton from '@/components/voice-button/voice-button.vue'

const WELCOME_TEXT = '您好！我是乐龄伴AI助手，可以协助您：\n\n1. 解读健康数据和检查报告\n2. 提供用药、睡眠、饮食和运动建议\n3. 介绍MRI脑健康分析、亲人绑定和硬件手表功能\n\n紧急情况请立即拨打120或联系家属。我会优先给出安全、易懂的建议。'

export default {
  components: { voiceButton },
  data() {
    return {
      input: '',
      loading: false,
      isChildTheme: false,
      scrollTop: 0,
      scrollTick: 0,
      nextId: 2,
      messages: [
        {
          id: 1,
          role: 'ai',
          content: WELCOME_TEXT,
          thinking: false,
          streaming: false,
          voiceReady: false,
          voiceText: '',
          autoSpeak: false
        }
      ]
    }
  },
  onLoad() {
    const userInfo = uni.getStorageSync('userInfo') || {}
    const userType = (userInfo.userType || uni.getStorageSync('loginEndType') || '').toUpperCase()
    this.isChildTheme = userType === 'CHILD'
    this.keyboardHandler = res => {
      this.keyboardHeight = res && typeof res.height === 'number' ? res.height : 0
      setTimeout(() => this.scrollToBottom(), 80)
    }
    if (typeof uni.onKeyboardHeightChange === 'function') {
      uni.onKeyboardHeightChange(this.keyboardHandler)
    }
    this.$nextTick(() => this.scrollToBottom())
  },
  onUnload() {
    if (this.keyboardHandler && typeof uni.offKeyboardHeightChange === 'function') {
      uni.offKeyboardHeightChange(this.keyboardHandler)
    }
  },
  methods: {
    scrollToBottom() {
      this.$nextTick(() => {
        this.scrollTick += 1
        this.scrollTop = 9999999 + this.scrollTick
      })
    },
    updateMessage(index, patch) {
      this.$set(this.messages, index, { ...this.messages[index], ...patch })
    },
    async send() {
      const question = this.input.trim()
      if (!question || this.loading) return

      const userMessage = { id: this.nextId++, role: 'user', content: question, thinking: false, streaming: false }
      const aiMessage = {
        id: this.nextId++,
        role: 'ai',
        content: '',
        thinking: true,
        streaming: true,
        voiceReady: false,
        voiceText: '',
        autoSpeak: true
      }
      this.messages.push(userMessage, aiMessage)
      const aiIndex = this.messages.length - 1
      this.input = ''
      this.loading = true
      this.scrollToBottom()

      let displayed = ''
      let received = ''
      const typewriter = createTypewriter(text => {
        displayed += text
        this.updateMessage(aiIndex, { content: displayed, thinking: false })
        this.scrollToBottom()
      })

      try {
        await streamSse({
          url: '/ai/chat/stream',
          data: { question },
          timeout: 180000,
          onStart: () => {
            this.updateMessage(aiIndex, { thinking: true })
          },
          onDelta: text => {
            received += text
            typewriter.push(text)
          }
        })

        // 文字还在逐字播放时就开始准备语音，避免等全文播放完才合成。
        if (received) {
          this.updateMessage(aiIndex, {
            voiceText: received,
            voiceReady: true,
            thinking: false
          })
        }

        typewriter.finish()
        await typewriter.wait()
        if (!displayed) {
          throw new Error('AI未返回有效回答，请稍后重试')
        }
        this.updateMessage(aiIndex, { streaming: false })
      } catch (error) {
        typewriter.finish()
        await typewriter.wait()
        console.error('AI流式接口调用失败:', error)
        const message = (error && error.message) || '网络连接失败，请检查网络后重试'
        this.updateMessage(aiIndex, {
          content: displayed || message,
          thinking: false,
          streaming: false,
          voiceReady: false
        })
      } finally {
        this.loading = false
        this.scrollToBottom()
      }
    }
  }
}
</script>

<style lang="scss">
page {
  height: 100%;
  background: #f3f4f6;
}

.chat-page {
  height: 100vh;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  background: linear-gradient(180deg, #fffaf0 0%, #f5f7f6 28%, #f3f4f6 100%);
}

.message-scroll {
  flex: 1;
  min-height: 0;
}

.message-list {
  padding: 24rpx 24rpx 32rpx;
}

.message-row {
  display: flex;
  align-items: flex-start;
  margin-bottom: 28rpx;
}

.message-row-user {
  flex-direction: row-reverse;
}

.avatar {
  width: 68rpx;
  height: 68rpx;
  border-radius: 50%;
  flex-shrink: 0;
  background: #fff;
}

.bubble {
  max-width: 76%;
  margin: 0 18rpx;
  padding: 22rpx 28rpx;
  border-radius: 24rpx;
  box-sizing: border-box;
}

.bubble-ai {
  background: #ffffff;
  color: #2b2b2b;
  border-top-left-radius: 8rpx;
  box-shadow: 0 8rpx 24rpx rgba(35, 82, 62, 0.07);
}

.bubble-user {
  background: linear-gradient(135deg, #f9c74f 0%, #f0a500 100%);
  color: #ffffff;
  border-top-right-radius: 8rpx;
}

.message-text {
  display: inline;
  font-size: 34rpx;
  line-height: 1.7;
  white-space: pre-wrap;
  word-break: break-word;
}

.thinking-text {
  font-size: 30rpx;
  color: #999999;
}

.stream-cursor {
  display: inline;
  margin-left: 4rpx;
  color: #d98a00;
  font-size: 30rpx;
  animation: blink 0.8s step-end infinite;
}

@keyframes blink {
  from, to { opacity: 0; }
  50% { opacity: 1; }
}

.composer {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 16rpx 22rpx calc(16rpx + env(safe-area-inset-bottom));
  border-top: 1rpx solid #e8ecea;
  background: #ffffff;
}

.composer-input {
  flex: 1;
  height: 76rpx;
  padding: 0 26rpx;
  border-radius: 18rpx;
  background: #f4f6f5;
  color: #222222;
  font-size: 32rpx;
}

.send-button {
  width: 132rpx;
  height: 76rpx;
  margin: 0;
  padding: 0;
  line-height: 76rpx;
  border-radius: 18rpx;
  border: 0;
  background: linear-gradient(135deg, #f9c74f 0%, #f0a500 100%);
  color: #ffffff;
  font-size: 30rpx;
}

.send-button.disabled {
  opacity: 0.45;
}

.chat-page.child-theme .send-button {
  background: linear-gradient(135deg, #57d68a 0%, #2fa96d 100%);
}

.chat-page.child-theme .stream-cursor {
  color: #2fa96d;
}
</style>