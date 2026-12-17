<template>
  <view class="ai-chat-panel" :class="{ 'child-theme': childTheme }">
    <view class="chat-history-panel" :class="{collapsed: !historyOpen}">
      <view class="chat-history-header" @tap="toggleHistory">
        <text class="chat-history-title">{{historyOpen ? '历史记录' : ''}}</text>
        <text class="chat-history-toggle">{{historyOpen ? '收起' : '展开'}}</text>
      </view>

      <scroll-view v-if="historyOpen" class="chat-history-scroll" scroll-y>
        <view v-if="historyLoading" class="chat-history-empty">加载中...</view>
        <view v-else-if="!chatHistory.length" class="chat-history-empty">暂无历史记录</view>
        <view
          v-for="record in chatHistory"
          :key="record.id"
          class="chat-history-item"
          @tap="openHistory(record)"
        >
          <view class="chat-history-item-top">
            <text class="chat-history-time">{{record.time}}</text>
            <text class="chat-history-delete" @tap.stop="deleteHistory(record)">×</text>
          </view>
          <text class="chat-history-question">{{record.question}}</text>
        </view>
      </scroll-view>
    </view>

    <view class="chat-main">
      <scroll-view
        class="chat-scroll"
        scroll-y
        :scroll-with-animation="false"
        :scroll-into-view="scrollIntoView"
      >
        <view class="chat-list">
          <chat-item
            v-for="msg in messages"
            :key="msg.id"
            :item="msg"
            :child-theme="childTheme"
          ></chat-item>
          <view id="chat-bottom" class="chat-bottom"></view>
        </view>
      </scroll-view>

      <chat-input-bar
        ref="inputBar"
        :send-state="sending"
        :child-theme="childTheme"
        :keyboard-height="keyboardHeight"
        @send="send"
      ></chat-input-bar>
    </view>
  </view>
</template>

<script>
import { BASE_URL } from '@/utils/request.js'
import { streamSse } from '@/utils/sse.js'
import { createTypewriter } from '@/utils/typewriter.js'
import chatInputBar from '@/components/chat-input-bar/chat-input-bar.vue'
import chatItem from '@/components/chat-item/chat-item.vue'

export default {
  name: 'ai-chat-panel',
  props: {
    childTheme: {
      type: Boolean,
      default: false
    }
  },
  components: {
    chatInputBar,
    chatItem
  },
  data() {
    return {
      messages: [],
      sending: false,
      scrollIntoView: '',
      nextId: 1,
      historyOpen: false,
      chatHistory: [],
      historyLoading: false,
      keyboardHeight: 0
    }
  },
  mounted() {
    this.loadChatHistory()
    this.messages.push({
      id: this.nextId++,
      type: 0,
      content: '您好！我是乐龄伴AI助手，可以帮您了解健康数据、用药提醒、脑健康分析、亲人绑定和养老服务。遇到胸痛、呼吸困难或意识异常，请立即拨打120。',
      icon: '/static/robot-avatar.jpg',
      end: true
    })
    this.keyboardHandler = res => {
      this.keyboardHeight = res && typeof res.height === 'number' ? Math.max(0, res.height) : 0
      setTimeout(() => this.scrollToBottom(), 80)
    }
    if (typeof uni.onKeyboardHeightChange === 'function') {
      uni.onKeyboardHeightChange(this.keyboardHandler)
    }
    this.scrollToBottom()
  },
  beforeDestroy() {
    if (this.keyboardHandler && typeof uni.offKeyboardHeightChange === 'function') {
      uni.offKeyboardHeightChange(this.keyboardHandler)
    }
  },
  methods: {
    toggleHistory() {
      this.historyOpen = !this.historyOpen
    },
    loadChatHistory() {
      this.historyLoading = true
      uni.request({
        url: BASE_URL + '/ai/history/list',
        method: 'GET',
        header: {
          'Authorization': uni.getStorageSync('authorzation') || ''
        },
        success: (res) => {
          const body = res.data || {}
          if (res.statusCode === 200 && body.code === '200') {
            this.chatHistory = (body.data || []).map(record => ({
              id: record.id,
              question: record.question,
              answer: record.answer,
              time: this.formatTime(record.createTime)
            }))
          } else {
            this.chatHistory = []
          }
        },
        fail: () => {
          this.chatHistory = []
        },
        complete: () => {
          this.historyLoading = false
        }
      })
    },
    deleteHistory(record) {
      if (!record || !record.id) return
      uni.showModal({
        title: '删除记录',
        content: '确定删除这条 AI 问答记录吗？',
        success: (res) => {
          if (!res.confirm) return
          uni.request({
            url: BASE_URL + '/ai/history/' + record.id,
            method: 'DELETE',
            header: {
              'Authorization': uni.getStorageSync('authorzation') || ''
            },
            success: (deleteRes) => {
              const body = deleteRes.data || {}
              if (deleteRes.statusCode === 200 && body.code === '200') {
                this.chatHistory = this.chatHistory.filter(item => item.id !== record.id)
              } else {
                uni.showToast({
                  title: body.msg || '删除失败',
                  icon: 'none'
                })
              }
            }
          })
        }
      })
    },
    openHistory(record) {
      if (!record) return
      this.messages = [
        {
          id: this.nextId++,
          type: 0,
          content: '您好！我是乐龄伴AI助手，可以帮您了解健康数据、用药提醒、脑健康分析、亲人绑定和养老服务。遇到胸痛、呼吸困难或意识异常，请立即拨打120。',
          icon: '/static/robot-avatar.jpg',
          end: true
        },
        {
          id: this.nextId++,
          type: 1,
          content: record.question,
          icon: '/static/avatar.png',
          end: true
        },
        {
          id: this.nextId++,
          type: 0,
          content: record.answer || '暂无回答',
          icon: '/static/robot-avatar.jpg',
          end: true
        }
      ]
      this.scrollToBottom()
    },
    formatTime(time) {
      if (!time) return ''
      if (typeof time === 'string') {
        return String(time).replace('T', ' ').substring(0, 16)
      }
      const date = new Date(time)
      const pad = (num) => num < 10 ? '0' + num : '' + num
      return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())} ${pad(date.getHours())}:${pad(date.getMinutes())}`
    },
    async send(msg) {
      const question = (msg || '').trim()
      if (!question || this.sending) return

      this.messages.push({
        id: this.nextId++,
        type: 1,
        content: question,
        icon: '/static/avatar.png',
        end: true
      })

      const loadingId = this.nextId++
      this.messages.push({
        id: loadingId,
        type: 0,
        content: '',
        icon: '/static/robot-avatar.jpg',
        end: false,
        autoSpeak: true,
        voiceReady: false,
        voiceText: ''
      })

      this.sending = true
      this.$refs.inputBar.setMsg('')
      this.scrollToBottom()

      let displayed = ''
      let received = ''
      const updateTarget = patch => {
        const index = this.messages.findIndex(item => item.id === loadingId)
        if (index < 0) return
        this.$set(this.messages, index, { ...this.messages[index], ...patch })
      }
      const typewriter = createTypewriter(text => {
        displayed += text
        updateTarget({ content: displayed, end: false })
        this.scrollToBottom()
      })

      try {
        await streamSse({
          url: '/ai/chat/stream',
          data: { question },
          timeout: 180000,
          onDelta: text => {
            received += text
            typewriter.push(text)
          }
        })

        // 全文已从网络收到后立即开始语音合成，文字继续逐字显示。
        if (received) {
          updateTarget({ voiceText: received, voiceReady: true })
        }

        typewriter.finish()
        await typewriter.wait()
        if (!displayed) {
          throw new Error('AI服务暂时不可用，请稍后再试。')
        }
        updateTarget({ end: true })
        this.loadChatHistory()
      } catch (error) {
        typewriter.finish()
        await typewriter.wait()
        console.error('AI流式接口调用失败:', error)
        const message = (error && error.message) || '网络连接失败，请检查网络后重试。'
        updateTarget({
          content: displayed || message,
          end: true,
          voiceReady: false
        })
      } finally {
        this.sending = false
        this.$nextTick(() => this.scrollToBottom())
      }
    },
    scrollToBottom() {
      this.scrollIntoView = ''
      this.$nextTick(() => {
        this.scrollIntoView = 'chat-bottom'
      })
    }
  }
}
</script>

<style lang="scss">
.ai-chat-panel {
  height: 100%;
  display: flex;
  flex-direction: row;
  background: #f8f8f8;
  overflow: hidden;
}

.chat-history-panel {
  width: 320rpx;
  height: 100%;
  flex-shrink: 0;
  background: #fffdf7;
  border-right: 1rpx solid #f3e7cb;
  display: flex;
  flex-direction: column;
  transition: width 0.25s ease;
  overflow: hidden;
}

.chat-history-panel.collapsed {
  width: 88rpx;
}

.chat-history-header {
  height: 100rpx;
  padding: 0 24rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: linear-gradient(135deg, #fff9ed 0%, #fff3d1 100%);
  border-bottom: 1rpx solid #f3e7cb;
}

.chat-history-panel.collapsed .chat-history-header {
  padding: 0;
  justify-content: center;
}

.chat-history-title {
  font-size: 34rpx;
  font-weight: 700;
  color: #5d4314;
  white-space: nowrap;
}

.chat-history-toggle {
  font-size: 27rpx;
  color: #d98a00;
}

.chat-history-panel.collapsed .chat-history-toggle {
  font-size: 26rpx;
}

.chat-history-scroll {
  flex: 1;
  min-height: 0;
  padding: 16rpx 16rpx 30rpx;
  box-sizing: border-box;
}

.chat-history-empty {
  padding: 70rpx 20rpx;
  text-align: center;
  color: #a08b61;
  font-size: 29rpx;
}

.chat-history-item {
  padding: 22rpx;
  margin-bottom: 14rpx;
  background: #fffbf1;
  border: 1rpx solid #f2e3c0;
  border-radius: 18rpx;
}

.chat-history-item-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12rpx;
}

.chat-history-time {
  font-size: 24rpx;
  color: #a08b61;
}

.chat-history-delete {
  width: 40rpx;
  height: 40rpx;
  line-height: 38rpx;
  text-align: center;
  color: #b08a43;
  border-radius: 50%;
  background: #f8ecd0;
  font-size: 28rpx;
}

.chat-history-question {
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  overflow: hidden;
  font-size: 30rpx;
  line-height: 1.5;
  color: #5d4314;
  word-break: break-all;
}

.chat-main {
  flex: 1;
  min-width: 0;
  height: 100%;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.chat-scroll {
  flex: 1;
  min-height: 0;
  height: 0;
  box-sizing: border-box;
}

.chat-list {
  padding: 10rpx 0 20rpx;
}

.chat-bottom {
  height: 1rpx;
}
.ai-chat-panel.child-theme {
  background: #eef8f1;
}

.ai-chat-panel.child-theme .chat-history-panel {
  background: #f7fcf9;
  border-right: 1rpx solid #d9efe2;
}

.ai-chat-panel.child-theme .chat-history-header {
  background: linear-gradient(135deg, #f1faf4 0%, #eaf7ef 100%);
  border-bottom: 1rpx solid #d9efe2;
}

.ai-chat-panel.child-theme .chat-history-title {
  color: #1d4931;
}

.ai-chat-panel.child-theme .chat-history-toggle {
  color: #2f855a;
}

.ai-chat-panel.child-theme .chat-history-empty {
  color: #6d8f7a;
}

.ai-chat-panel.child-theme .chat-history-item {
  background: #f4fbf6;
  border: 1rpx solid #cfe9d8;
}

.ai-chat-panel.child-theme .chat-history-time {
  color: #6d8f7a;
}

.ai-chat-panel.child-theme .chat-history-delete {
  color: #4f8a66;
  background: #dff0e6;
}

.ai-chat-panel.child-theme .chat-history-question {
  color: #1d4931;
}
</style>
