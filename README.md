# Document Converter Framework

一個結合 Python OOP 與函數式編程的文檔轉換框架。
支援 JSON, TOML, YAML, 與 HTML5 (Definition List) 之間的雙向轉換與自動鏈式調用（Pipeline）。

## 架構設計
1. **Converter (轉換器層)**: 抽象基底類別，負責單一格式對單一格式的轉換。
2. **ConverterRegistry (註冊表層)**: 單例模式（Singleton），集中管理所有轉換器實例。
3. **Pipeline (管道層)**: 組合多個轉換器，按順序執行鏈式轉換。
4. **convert() (進入點)**: 核心函數，透過廣度優先搜尋 (BFS) 自動尋找最短路徑並執行轉換。