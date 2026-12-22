# WorkMate 0.5.0 RC

[English](README.md) · [发行下载](https://github.com/xhy1314250-cloud/WorkMate/releases/tag/v0.5.0-rc) · [许可原文](LICENSE)

仅个人非商业用途免费。企业内部使用、为客户服务或自由职业等商业用途需另购授权。修改及再分发请遵守许可证。可通过 [GitHub Issues](https://github.com/xhy1314250-cloud/WorkMate/issues/new?title=Commercial%20licence%20enquiry) 咨询，请勿公开个人信息或客户资料。

Windows 版任选便携 ZIP 或未签名安装程序。安装版路径为 %LOCALAPPDATA%\Programs\WorkMate-0.5.0-rc 。在程序目录执行 python -m pip install -r requirements.txt 安装依赖。Lite 版下载 HTML 即可单独使用。

# WorkMate v0.5 · 按行业出单

1. 在「设置」选择默认职业，或在「模板」直接切换经营行业。两处共用企业级设置，并非按每位终端客户单独设定。切换行业不改变历史工单。行业之间共享客户和收款开票台账。
2. 「模板」只显示当前行业的表单，另有「新建报价」和「新建发票」。直接创建会产生一张工单。已有工单请从原工单底部创建单据，以免重复建单。历史已收款的工单可直接开票，已有累计款会作为期初收款保留。
3. 单价为澳元。默认未注册 GST，不加税。已注册且全部项目均适用 10% 时，可选 GST 模式，输入未税单价，每行四舍五入到分，再合计。请先在设置中填写企业资料、ABN、付款说明。ABN 仅检查位数。暂不支持混合税率、含税价倒算、财务对账、退款和贷项通知单。
4. 一张工单可有一张报价和一张发票。报价未转发票时可编辑，保存覆盖原报价。转发票时可修订明细，原报价保留。签发后金额和项目不可再改。确认前请核对客户、地址、税务处理及价格。未转票报价不计入日历金额。日历按上门日期汇总，仍包含无报价、无发票的普通工单，不能当作账簿。
5. 「收款开票」按姓名、地址、编号搜索。打开未结清发票可逐次登记收款，不实际扣款。收款凭据为累计清单。打印区域可切换单据语言。手输内容原样保留。
6. 旧版升级前先导出 JSON，关闭旧服务再启动新版。不要用旧版编辑含新单据的备份。Windows 版沿用本机数据库，Lite 需另行导入 JSON。导入会替换当前记录。
7. 单据使用前请参考 https://business.gov.au/finance/payments-and-invoicing/how-to-invoice 核对适用要求。本版未经会计或税务审计。

## Quick guide

Switch Business industry in Templates. Each profession has its own forms plus Quote and Invoice. Start from a saved job to avoid creating a second one. Edit quotes before conversion. Issued invoice lines are locked. Billing records payments without charging customers. Receipts show cumulative payments. Prices are in AUD. Use the 10% option only for registered businesses with wholly taxable items and GST-exclusive unit prices.


## 首次使用

1. 先在旧版“设置 → 导出备份”保存 JSON，保留旧版和原始照片。不要通过清理浏览器迁移。
2. 解压整个 ZIP，双击 Start-WorkMate.cmd，保持窗口运行。程序用 Python 在本机 127.0.0.1:8876 启动，浏览器自动打开。不要单独打开包内的 WorkMate.html。关闭命令窗口即停止服务，下次重新启动使用新链接。会话地址请勿转发。
3. 本机需要 Python 3.11+、Pillow 和 cryptography。缺少依赖时在解压目录运行 python -m pip install -r requirements.txt，首次下载需要联网。测试环境为 Windows、Python 3.14、Pillow 12.3.0、cryptography 50.0.0。不要对公网开放端口。
4. 已有数据请进入“设置 → 从 WorkMate JSON 文件恢复”选择旧版导出。确认前核对数量，导入会替换而非合并。首次使用也可以直接创建企业资料。导入后抽查照片、地址、金额与记录数量。单次请求限制 256 MiB，建议用小批量图片并先试用。
5. 右上角切换中文和 English。打印时另选语言，用户输入保留原文。发票、报价、收款凭据仍为草稿。

## 照片日历

- 选日期 → 拍照或选择照片 → 选择客户 → 选择常用地址或输入本次地址 → 保存照片到日历。点击日期查看当日所有客户卡片。月历每格只放一张代表图，点击卡片照片看大图和地址，左右切换。地址作为卡片信息展示，不写进原图。
- 首页默认新建工单。已有预约时先在“关联工单”选中预约，可避免重复。新建客户可填默认地址，既有客户可从历史地址选择。修改本次地址不会改变客户默认地址。切换客户会改变整张工单的归属。不同客户的照片请分批选。
- “保存照片到日历”保留当前阶段。“完工并记入日历”另记录完工日期，金额仍按上门日期汇总。模板及阶段自动选择沿用文件名、职业和工单规则，不分析图像内容。
- Lite 是单独提供的单文件浏览器试用版，使用 IndexedDB。Lite 与 Windows 数据独立，依靠 JSON 手动迁移，不会自动同步。

## 数据和恢复

- 工作目录 %LOCALAPPDATA%\LocalVault\WorkMate。workmate.sqlite3 存客户、企业、工单和照片引用，Photos 保存最长边 1600 像素的 JPEG，Thumbs 存缩略图。请保留原图。不要直接移动、删除或在云盘运行活动数据库。
- 每次提交后在 History 保存元数据，复用 Photos。保留最近 30 份，以及最近 7 个有保存记录的日期、4 个周、12 个月各自最新的一份。老照片不会自动删除。本机数据及 JSON 不加密。本机恢复点不能抵御硬盘损坏或原始照片丢失。
- 设置中输入已存在的本地同步目录或外接盘路径，例如 D:\MyBackups。新建时两次输入至少 10 位的密码，点击创建。程序生成 WorkMate-Vault 文件夹。请单独保管密码，忘记无法恢复。每次服务重启后，用原上级目录和密码选择“解锁已有备份库”，再点立即备份。解锁后每次保存自动写入加密副本。退出或锁定后暂停外部备份。断开时先检查本机保存，重连后立即备份并校验。
- 外部备份按照片去重，历史版本不自动删除。需定期查看剩余容量。密码经 scrypt 派生密钥，使用 AES-GCM。外部文件的大小、写入时间和照片摘要仍可见。同步客户端是否上传成功需另行核实。不要从两台电脑同时写入同一库。
- 换机请先下载整个 WorkMate-Vault，确保所有文件实际可读取。打开新版 → 设置 → 输入其上一级目录和原密码 → 解锁已有备份库 → 选加密恢复点 → 校验 → 确认恢复。恢复会替换本机数据。先核对版本再尝试备份。校验失败不要覆盖现有备份。请用测试记录先演练恢复。
- 本版为单机试用软件，不含官方云账号、多设备实时同步或自动在线交付。使用合成数据验证过工作流程，尚未经过大规模数据、真实云盘和 iPhone 实机测试。

## English quick start

Extract the ZIP and run Start-WorkMate.cmd. Keep the console open. Install the dependencies above if missing. Import your previous JSON from Settings only after exporting the current records. Import replaces the local dataset. Select a diary day, choose photos, select a client and a saved or one-off address, then save to the diary. Click any thumbnail to view its client and job site.

Use a separate synced folder or external drive as the parent of WorkMate-Vault. Unlock it on each server start. Check your sync provider and verify a restore point before relying on it. Preserve the entire vault and the password separately. The local database, photos and JSON are unencrypted. No shared live database or cloud service is included.

