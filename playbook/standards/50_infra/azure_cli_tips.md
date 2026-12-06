# Azure CLI コマンド活用 Tips 集

## 1. アカウント（サブスクリプション）操作

### 認証されているアカウント一覧の表示

すべてのアカウントをテーブル形式で一覧表示

```bash
az account list --output table
```

現在アクティブ（選択中）のサブスクリプションのみを表示

```bash
az account show --output table
```

### アクティブなアカウント（サブスクリプション）の切り替え

サブスクリプション名、またはサブスクリプションIDを指定して切り替え

```bash
az account set --subscription "サブスクリプション名またはID"
```

切り替わったことを確認

```bash
az account show --query "{Name:name, Id:id, State:state}" --output json
```

## 2. AKS (Azure Kubernetes Service) 操作

> **前提:** `az aks get-credentials --resource-group <RG名> --name <AKS名>` を実行し、Kubeconfig が設定されている必要があります。

### AKS コンテナ（ポッド）一覧の取得

特定の名前空間のポッドを一覧表示

```bash
kubectl get pods -n <名前空間名>
```

すべての名前空間のポッドを一覧表示

```bash
kubectl get pods --all-namespaces
```

より詳細な情報（IPや配置されているノード）を含めて表示

```bash
kubectl get pods -n <名前空間名> -o wide
```

### AKS コンテナ詳細設定一覧（定義・状態）の取得

特定のポッドの詳細な設定と現在のステータス・イベントを表示

```bash
kubectl describe pod <ポッド名> -n <名前空間名>
```

ポッドのマニフェスト（YAML定義）をそのまま出力

```bash
kubectl get pod <ポッド名> -n <名前空間名> -o yaml
```

## 3. Azure ネットワーク & リソース一覧

### アプリケーション ゲートウェイ (Application Gateway) 一覧の取得

現在のサブスクリプション内のすべての Application Gateway を一覧表示

```bash
az network application-gateway list --output table
```

特定のリソースグループ内の Application Gateway を一覧表示

```bash
az network application-gateway list --resource-group <リソースグループ名> --output table
```

特定の Application Gateway の詳細設定を JSON で取得

```bash
az network application-gateway show --name <AppGW名> --resource-group <リソースグループ名> --output json
```

### ストレージ アカウント (Storage Account) 一覧の取得

すべてのストレージアカウントを一覧表示

```bash
az storage account list --output table
```

特定のリソースグループ内のストレージアカウントを一覧表示

```bash
az storage account list --resource-group <リソースグループ名> --output table
```

### Key Vault 一覧の取得

すべての Key Vault を一覧表示

```bash
az keyvault list --output table
```

特定のリソースグループ内の Key Vault を一覧表示

```bash
az keyvault list --resource-group <リソースグループ名> --output table
```

## 4. 共通オプション（Tips）

人間が見やすく確認しやすい表形式で出力

```bash
--output table
```

プログラムでの処理や、すべての詳細パラメータを確認したい場合に出力

```bash
--output json
```

構造化された設定値の確認に見やすい形式で出力

```bash
--output yaml
```

JSON 出力から特定の項目だけをフィルタリング・抽出（JMESPath 形式）

```bash
az keyvault list --query "[].{Name:name, Location:location}" -o table
```
