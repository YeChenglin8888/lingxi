/// <reference types="@dcloudio/types" />

declare module '*.vue' {
  import type { DefineComponent } from 'vue'
  const component: DefineComponent<object, object, unknown>
  export default component
}

// 扩展 uni 类型
declare namespace UniNamespace {
  interface LoginRes {
    code: string
  }
}

// 扩展全局变量
declare const uni: UniNamespace.Uni

// 定义在全局的接口类型
interface AnyObject {
  [key: string]: any
}