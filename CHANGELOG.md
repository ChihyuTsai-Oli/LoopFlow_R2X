# Changelog

## [1.1.0] - 2026-12-31

R2O 那組在 R2O Config 與 R2O Model 之間新增 **R2O ReMaterials**（`ROReMaterials`），共十三顆按鈕。這顆按鈕需要 Rhino to OctaneRender Sync `2.2.0` 以上。既有按鈕不變。裝完須完全關 Rhino 再開。

Adds **R2O ReMaterials** (`ROReMaterials`) between R2O Config and R2O Model, for thirteen buttons in total. This button needs Rhino to OctaneRender Sync `2.2.0` or later. Existing buttons are unchanged. Quit Rhino completely after install.

## [1.0.5] - 2026-11-17

Package Manager 的套件縮圖改為淺色稿。工具列圖示與指令不變。Rhino 8 與 Rhino 9 共用同一份 `rh8_0` yak，相容版已完成並通過安裝驗收。不要覆寫 `v1.0.4`。yak 145,195 bytes，SHA-256 `42071E9B3EA4EBD8C8B68011801132D6D16AE69AB260A1FEEBF758F0705FD324`。

## [1.0.4] - 2026-11-17

工具列與 R2B／R2O／R2M 十二顆按鈕換新版淺／深色 SVG，指令不變。安裝驗收通過。yak 445,084 bytes，SHA-256 `9D5726B37CFE7CD9E6AA5484739869734274717A25A574FA95E1EFEF61FFE2AE`。GitHub Release 與 Package Manager 已上架。不要覆寫 `v1.0.3`。

## [1.0.3] - 2026-11-10

Rhino 8 工具列已從 R2B／R2O／R2M 重建，帶入各產品按鈕的淺／深色 SVG。不要覆寫 `v1.0.2`。裝完須完全關 Rhino 再開。

Rhino 9 Package Manager 可安裝本套件（2026-11-04）。執行測試進行中；公開系統需求仍是 Rhino 8。

## [1.0.2] - 2026-10-12

R2M 那四顆按鈕的名稱改為 **R2M Open**、**R2M Storey**、**R2M Models**、**R2M Inbound**。不要覆寫 `v1.0.1`。

## [1.0.1] - 2026-10-12

組與組之間改為分隔條。1.0.0 的兩格會顯示成沒有圖示的按鈕。不要覆寫 `v1.0.0`。

## [1.0.0] - 2026-10-12

- 選用的整併工具列 **LoopFlow R2X**：R2B、R2O、R2M 各 4 顆按鈕，組與組之間有分隔條。三個產品仍會各自開分頁。
- 按鈕圖示與指令從各產品現有工具列複製。未安裝的產品，按下後 Rhino 會回報找不到指令。
- 本套件只提供工具列，不負責同步，也不取代那三個產品。
