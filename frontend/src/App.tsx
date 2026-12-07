import { ChangeEvent, FormEvent, useEffect, useMemo, useState } from "react";
import { createContract, createModule, createUser, deleteModule, getDashboardSummary, getModuleData, getProfile, login, ModuleKey, Profile, DashboardSummary, updateContract, updateModule, updateUser, getNotifications, getUnreadNotificationCount, markNotificationRead, markAllNotificationsRead, NotificationItem, AttachmentItem, getAttachments, uploadAttachment, downloadAttachment, deleteAttachment, exportModuleCsv } from "./api";

const modules: { key: ModuleKey; label: string; icon: string }[] = [
  { key: "buildings", label: "المباني", icon: "▦" },
  { key: "spaces", label: "المساحات", icon: "⌂" },
  { key: "assets", label: "الأصول", icon: "⚙" },
  { key: "maintenance", label: "طلبات الصيانة", icon: "🔧" },
  { key: "work-orders", label: "أوامر العمل", icon: "▤" },
  { key: "inventory", label: "المخزون", icon: "▣" },
  { key: "contracts", label: "العقود", icon: "▧" },
  { key: "work-order-materials", label: "مواد أوامر العمل", icon: "▣" },
  { key: "audit-logs", label: "سجل التدقيق", icon: "◷" },
  { key: "users", label: "المستخدمون", icon: "♙" },
];

const titles: Record<ModuleKey, string[]> = {
  buildings: ["building_code", "name_ar", "city", "number_of_floors", "operational_status"],
  spaces: ["space_code", "name_ar", "space_type", "floor_number", "area"],
  assets: ["asset_code", "name_ar", "category", "asset_status", "criticality"],
  maintenance: ["request_number", "title_ar", "priority", "request_status", "requested_at"],
  "work-orders": ["work_order_number", "title_ar", "work_type", "priority", "status"],
  "work-order-materials": ["work_order_id", "inventory_item_id", "quantity_used", "unit_cost", "created_at"],
  "audit-logs": ["action", "entity_type", "entity_id", "user_id", "created_at"],
  inventory: ["item_code", "name_ar", "quantity", "minimum_quantity", "unit_cost"],
  contracts: ["contract_number", "title_ar", "contractor_name", "contract_status", "end_date"],
  users: ["full_name_ar", "email", "role", "preferred_language", "is_active"],
};

const editFields: Record<ModuleKey, string[]> = {
  buildings: ["building_code", "name_ar", "name_en", "name_fr", "building_type", "address", "city", "country", "total_area", "number_of_floors", "construction_year", "operational_status"],
  spaces: ["building_id", "parent_space_id", "space_code", "name_ar", "name_en", "name_fr", "space_type", "floor_number", "area"],
  assets: ["building_id", "space_id", "asset_code", "name_ar", "name_en", "name_fr", "category", "manufacturer", "model", "serial_number", "purchase_date", "warranty_expiry", "installation_date", "asset_status", "criticality", "notes"],
  maintenance: ["building_id", "asset_id", "requester_id", "request_number", "title_ar", "title_en", "title_fr", "description", "priority", "request_status"],
  "work-orders": ["request_id", "building_id", "asset_id", "assigned_to", "work_order_number", "title_ar", "title_en", "title_fr", "description", "work_type", "priority", "status", "scheduled_start", "scheduled_end", "actual_start", "actual_end", "labor_cost", "material_cost"],
  inventory: ["item_code", "name_ar", "name_en", "name_fr", "category", "unit", "quantity", "minimum_quantity", "unit_cost"],
  "work-order-materials": ["quantity_used", "unit_cost"],
  contracts: ["contract_number", "title_ar", "title_en", "title_fr", "contractor_name", "start_date", "end_date", "contract_value", "contract_status"],
  users: ["full_name_ar", "full_name_en", "email", "phone", "role", "preferred_language", "password"],
  "audit-logs": [],
};

const labels: Record<string, string> = {
  building_code: "رمز المبنى",
  name_ar: "الاسم",
  city: "المدينة",
  number_of_floors: "الطوابق",
  operational_status: "الحالة التشغيلية",
  space_code: "رمز المساحة",
  space_type: "نوع المساحة",
  floor_number: "الطابق",
  area: "المساحة",
  asset_code: "رمز الأصل",
  category: "التصنيف",
  asset_status: "حالة الأصل",
  criticality: "الأهمية",
  request_number: "رقم الطلب",
  title_ar: "العنوان",
  priority: "الأولوية",
  request_status: "حالة الطلب",
  requested_at: "تاريخ الطلب",
  work_order_number: "رقم أمر العمل",
  work_type: "نوع العمل",
  status: "الحالة",
  action: "العملية",
  entity_type: "نوع السجل",
  entity_id: "معرّف السجل",
  user_id: "معرّف المستخدم",
  work_order_id: "معرّف أمر العمل",
  inventory_item_id: "معرّف الصنف",
  quantity_used: "الكمية المستخدمة",
  created_at: "تاريخ الإنشاء",
  item_code: "رمز الصنف",
  quantity: "الكمية",
  minimum_quantity: "حد إعادة الطلب",
  unit_cost: "تكلفة الوحدة",
  contract_number: "رقم العقد",
  contractor_name: "المقاول",
  contract_status: "حالة العقد",
  end_date: "تاريخ الانتهاء",
  full_name_ar: "اسم المستخدم",
  email: "البريد الإلكتروني",
  role: "الدور",
  preferred_language: "اللغة",
  is_active: "نشط",
  full_name_en: "الاسم بالإنجليزية",
  name_en: "الاسم بالإنجليزية",
  name_fr: "الاسم بالفرنسية",
  building_type: "نوع المبنى",
  address: "العنوان",
  country: "الدولة",
  total_area: "المساحة الإجمالية",
  construction_year: "سنة الإنشاء",
  parent_space_id: "المساحة الرئيسية",
  model: "الطراز",
  serial_number: "الرقم التسلسلي",
  purchase_date: "تاريخ الشراء",
  warranty_expiry: "انتهاء الضمان",
  installation_date: "تاريخ التركيب",
  requester_id: "مقدم الطلب",
  title_en: "العنوان بالإنجليزية",
  title_fr: "العنوان بالفرنسية",
  description: "الوصف",
  assigned_to: "الفني المسؤول",
  scheduled_start: "بداية الجدولة",
  scheduled_end: "نهاية الجدولة",
  labor_cost: "تكلفة العمالة",
  material_cost: "تكلفة المواد",
  unit: "الوحدة",
  password: "كلمة مرور جديدة",
  notes: "ملاحظات",
};

export default function App() {
  const [token, setToken] = useState(sessionStorage.getItem("bina_token") ?? "");
  const [profile, setProfile] = useState<Profile | null>(null);
  const [organizationCode, setOrganizationCode] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [active, setActive] = useState<ModuleKey | "dashboard">("dashboard");
  const [rows, setRows] = useState<Record<string, unknown>[]>([]);
  const [loading, setLoading] = useState(false);
  const [showCreate, setShowCreate] = useState(false);
  const [editingRow, setEditingRow] = useState<Record<string, unknown> | null>(null);
  const [notice, setNotice] = useState("");
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [summaryLoading, setSummaryLoading] = useState(false);
  const [notifications, setNotifications] = useState<NotificationItem[]>([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const [showNotifications, setShowNotifications] = useState(false);
  const [attachmentTarget, setAttachmentTarget] = useState<{ type: string; id: string; label: string } | null>(null);
  const [attachmentItems, setAttachmentItems] = useState<AttachmentItem[]>([]);
  const [attachmentBusy, setAttachmentBusy] = useState(false);

  useEffect(() => {
    if (!token) return;
    getProfile(token).then(setProfile).catch(() => {
      sessionStorage.removeItem("bina_token"); setToken(""); setProfile(null);
    });
  }, [token]);

  useEffect(() => {
    if (!token || !profile) return;
    let activeRequest = true;
    setSummaryLoading(true);
    getDashboardSummary(token)
      .then(data => { if (activeRequest) setSummary(data); })
      .catch(e => { if (activeRequest) setError(e instanceof Error ? e.message : "تعذر تحميل مؤشرات لوحة التحكم"); })
      .finally(() => { if (activeRequest) setSummaryLoading(false); });
    return () => { activeRequest = false; };
  }, [token, profile?.id]);

  useEffect(() => {
    if (token && profile) void refreshNotificationCount(token);
  }, [token, profile?.id]);

  async function refreshNotificationCount(currentToken = token) {
    if (!currentToken) return;
    try { const result = await getUnreadNotificationCount(currentToken); setUnreadCount(result.unread_count); }
    catch { /* Keep the workspace usable if notification loading is unavailable. */ }
  }

  async function openNotifications() {
    setShowNotifications(value => !value);
    if (!showNotifications) {
      try { setNotifications(await getNotifications(token)); await refreshNotificationCount(token); }
      catch (e) { setError(e instanceof Error ? e.message : "تعذر تحميل الإشعارات"); }
    }
  }

  async function readNotification(id: string) {
    try { await markNotificationRead(token, id); setNotifications(items => items.map(item => item.id === id ? { ...item, is_read: true } : item)); await refreshNotificationCount(); }
    catch (e) { setError(e instanceof Error ? e.message : "تعذر تحديث الإشعار"); }
  }

  async function readAllNotifications() {
    try { await markAllNotificationsRead(token); setNotifications(items => items.map(item => ({ ...item, is_read: true }))); setUnreadCount(0); }
    catch (e) { setError(e instanceof Error ? e.message : "تعذر تحديد الإشعارات كمقروءة"); }
  }

  async function exportCurrentModule() {
    if (active === "dashboard") return;
    setBusy(true); setError("");
    try {
      const blob = await exportModuleCsv(token, active);
      const url = URL.createObjectURL(blob); const link = document.createElement("a");
      link.href = url; link.download = `bina-${active}.csv`; document.body.appendChild(link); link.click(); link.remove(); URL.revokeObjectURL(url);
      setNotice("تم تجهيز ملف CSV للتنزيل.");
    } catch (e) { setError(e instanceof Error ? e.message : "تعذر تصدير التقرير"); }
    finally { setBusy(false); }
  }

  async function openAttachments(row: Record<string, unknown>) {
    if (!row.id) return;
    const typeMap: Record<string, string> = { buildings: "building", assets: "asset", maintenance: "maintenance", "work-orders": "work_order" };
    const type = typeMap[active];
    if (!type) return;
    const target = { type, id: String(row.id), label: String(row.name_ar ?? row.title_ar ?? row.asset_code ?? row.building_code ?? row.request_number ?? row.work_order_number ?? row.id) };
    setAttachmentTarget(target); setAttachmentBusy(true); setError("");
    try { setAttachmentItems(await getAttachments(token, target.type, target.id)); }
    catch (e) { setError(e instanceof Error ? e.message : "تعذر تحميل المرفقات"); setAttachmentItems([]); }
    finally { setAttachmentBusy(false); }
  }

  async function uploadSelectedAttachment(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file || !attachmentTarget) return;
    setAttachmentBusy(true); setError("");
    try {
      await uploadAttachment(token, attachmentTarget.type, attachmentTarget.id, file);
      setAttachmentItems(await getAttachments(token, attachmentTarget.type, attachmentTarget.id));
      setNotice("تم رفع المرفق بنجاح.");
    } catch (e) { setError(e instanceof Error ? e.message : "تعذر رفع المرفق"); }
    finally { setAttachmentBusy(false); event.target.value = ""; }
  }

  async function saveAttachment(item: AttachmentItem) {
    try { const blob = await downloadAttachment(token, item.id); const url = URL.createObjectURL(blob); const link = document.createElement("a"); link.href = url; link.download = item.original_filename; document.body.appendChild(link); link.click(); link.remove(); URL.revokeObjectURL(url); }
    catch (e) { setError(e instanceof Error ? e.message : "تعذر تنزيل المرفق"); }
  }

  async function removeAttachment(item: AttachmentItem) {
    if (!attachmentTarget || !window.confirm("هل تريد حذف هذا المرفق؟")) return;
    setAttachmentBusy(true);
    try { await deleteAttachment(token, item.id); setAttachmentItems(items => items.filter(entry => entry.id !== item.id)); setNotice("تم حذف المرفق."); }
    catch (e) { setError(e instanceof Error ? e.message : "تعذر حذف المرفق"); }
    finally { setAttachmentBusy(false); }
  }

  async function loadModule(key: ModuleKey, currentToken = token, currentProfile = profile) {
    if (!currentProfile) return;
    setActive(key); setLoading(true); setError(""); setNotice(""); setEditingRow(null); setShowCreate(false); setAttachmentTarget(null); setAttachmentItems([]);
    try { setRows(await getModuleData(currentToken, currentProfile.organization_id, key)); }
    catch (e) { setRows([]); setError(e instanceof Error ? e.message : "تعذر تحميل البيانات"); }
    finally { setLoading(false); }
  }

  async function submitLogin(event: FormEvent) {
    event.preventDefault(); setError(""); setBusy(true);
    try {
      const result = await login(organizationCode, email, password);
      sessionStorage.setItem("bina_token", result.access_token);
      setProfile(result.user); setToken(result.access_token);
    } catch (e) { setError(e instanceof Error ? e.message : "حدث خطأ غير متوقع"); }
    finally { setBusy(false); }
  }

  async function submitCreate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); if (!profile) return;
    const form = new FormData(event.currentTarget);
    const data: Record<string, unknown> = Object.fromEntries([...form.entries()].filter(([, value]) => value !== ""));
    setBusy(true); setError(""); setNotice("");
    try {
      if (editingRow) {
        if (active === "users") {
          await updateUser(token, String(editingRow.id), data);
        } else if (active === "contracts") {
          if (data.contract_value) data.contract_value = Number(data.contract_value);
          await updateContract(token, String(editingRow.id), data);
        } else {
          const updatePayload = profile.role === "technician" ? data : { ...editingRow, ...data };
          await updateModule(token, active as ModuleKey, String(editingRow.id), updatePayload);
        }
      } else if (active === "users") {
        await createUser(token, data);
      } else if (active === "contracts") {
        if (data.contract_value) data.contract_value = Number(data.contract_value);
        await createContract(token, data);
      } else {
        if (active !== "spaces") data.organization_id = profile.organization_id;
        if (active === "maintenance") data.requester_id = profile.id;
        await createModule(token, profile.organization_id, active as ModuleKey, data);
      }
      const message = editingRow ? "تم تحديث السجل بنجاح." : active === "users" ? "تم إنشاء المستخدم بنجاح." : active === "contracts" ? "تم إنشاء العقد بنجاح." : "تم إنشاء السجل بنجاح.";
      setShowCreate(false); setEditingRow(null);
      await loadModule(active as ModuleKey);
      setNotice(message);
    } catch (e) { setError(e instanceof Error ? e.message : "تعذر حفظ البيانات"); }
    finally { setBusy(false); }
  }

  async function deleteRow(id: string) {
    if (!window.confirm("هل تريد حذف هذا السجل؟ قد يُرفض الحذف إذا كان مرتبطاً بسجلات أخرى.")) return;
    setError(""); setNotice("");
    try {
      await deleteModule(token, active as ModuleKey, id);
      await loadModule(active as ModuleKey);
      setNotice("تم حذف السجل.");
    } catch (e) { setError(e instanceof Error ? e.message : "تعذر حذف السجل"); }
  }

  function startEdit(row: Record<string, unknown>) {
    setEditingRow(row);
    setShowCreate(true);
    setError("");
    setNotice("");
  }

  async function toggleUser(row: Record<string, unknown>) {
    const id = String(row.id);
    const nextActive = !Boolean(row.is_active);
    setError("");
    try {
      await updateUser(token, id, { is_active: nextActive });
      await loadModule("users");
      setNotice(nextActive ? "تم تفعيل المستخدم." : "تم تعطيل المستخدم.");
    } catch (e) { setError(e instanceof Error ? e.message : "تعذر تحديث المستخدم"); }
  }

  async function toggleContract(row: Record<string, unknown>) {
    const id = String(row.id);
    const nextStatus = row.contract_status === "closed" ? "active" : "closed";
    setError("");
    try {
      await updateContract(token, id, { contract_status: nextStatus });
      await loadModule("contracts");
      setNotice(nextStatus === "closed" ? "تم إغلاق العقد." : "تم إعادة فتح العقد.");
    } catch (e) { setError(e instanceof Error ? e.message : "تعذر تحديث العقد"); }
  }

  const canManage = profile?.role === "admin" || profile?.role === "manager";
  const canManageUsers = profile?.role === "admin" || profile?.role === "manager";
  const canManageAttachments = ["admin", "manager", "engineer"].includes(profile?.role ?? "");
  const attachmentTargetRow = attachmentTarget ? rows.find(row => String(row.id) === attachmentTarget.id) : undefined;
  const technicianCanManageTargetAttachments = profile?.role === "technician"
    && attachmentTarget?.type === "work_order"
    && attachmentTargetRow?.assigned_to === profile?.id;
  const canUploadAttachments = canManageAttachments || technicianCanManageTargetAttachments;
  const canDeleteAttachment = (item: AttachmentItem) => canManageAttachments
    || (technicianCanManageTargetAttachments && item.uploaded_by === profile?.id);
  const canViewAttachmentsActive = ["buildings", "assets", "maintenance", "work-orders"].includes(active);
  const managerWritableModules = ["buildings", "spaces", "assets", "maintenance", "work-orders", "inventory", "work-order-materials", "contracts", "users"];
  const engineerWritableModules = ["buildings", "spaces", "assets", "maintenance", "work-orders", "inventory", "work-order-materials"];
  const canCreateActive = (canManage && managerWritableModules.includes(active)) || (profile?.role === "engineer" && engineerWritableModules.includes(active)) || (profile?.role === "technician" && ["maintenance", "work-order-materials"].includes(active));
  const canEditActive = (canManage && managerWritableModules.includes(active)) || (profile?.role === "engineer" && engineerWritableModules.includes(active)) || (profile?.role === "technician" && ["maintenance", "work-orders", "work-order-materials"].includes(active));
  const canDeleteActive = (canManage && managerWritableModules.filter(module => module !== "users").includes(active)) || (profile?.role === "engineer" && engineerWritableModules.includes(active));
  const visibleModules = useMemo(() => modules.filter(m => !["users", "audit-logs"].includes(m.key) || canManageUsers), [canManageUsers]);

  if (!token || !profile) return (
    <main className="login-shell"><section className="login-card">
      <div className="brand-mark">B</div><p className="eyebrow">BINA PLATFORM</p>
      <h1>مرحباً بعودتك</h1><p className="muted">منصة إدارة وتشغيل وصيانة المرافق</p>
      <form onSubmit={submitLogin}>
        <label>رمز المؤسسة<input required value={organizationCode} onChange={e => setOrganizationCode(e.target.value)} autoComplete="organization" /></label>
        <label>البريد الإلكتروني<input type="email" required value={email} onChange={e => setEmail(e.target.value)} autoComplete="username" /></label>
        <label>كلمة المرور<input type="password" required value={password} onChange={e => setPassword(e.target.value)} autoComplete="current-password" /></label>
        {error && <p className="error" role="alert">{error}</p>}
        <button disabled={busy}>{busy ? "جارٍ تسجيل الدخول..." : "تسجيل الدخول"}</button>
      </form><small>يتم إنشاء المؤسسة والمدير الأول عبر إجراء التهيئة الأولية الآمن.</small>
    </section></main>
  );

  const activeLabel = modules.find(m => m.key === active)?.label ?? "لوحة التحكم";
  const columns = active === "dashboard" ? [] : titles[active as ModuleKey];

  return <main className="app-shell">
    <aside className="sidebar">
      <div className="brand"><span className="brand-mark small">B</span><strong>BINA</strong></div>
      <nav>
        <button className={active === "dashboard" ? "nav-item active" : "nav-item"} onClick={() => { setActive("dashboard"); setRows([]); setError(""); }}>▦　لوحة التحكم</button>
        {visibleModules.map(m => <button key={m.key} className={active === m.key ? "nav-item active" : "nav-item"} onClick={() => loadModule(m.key)}>{m.icon}　{m.label}</button>)}
      </nav>
      <button className="logout" onClick={() => { sessionStorage.removeItem("bina_token"); setToken(""); setProfile(null); setRows([]); }}>تسجيل الخروج</button>
    </aside>
    <section className="workspace">
      <header><div><p className="eyebrow">مساحة العمل</p><h1>{active === "dashboard" ? "لوحة التحكم" : activeLabel}</h1></div><div className="header-actions"><button className="notification-toggle" onClick={openNotifications} aria-expanded={showNotifications}>الإشعارات <span>{unreadCount}</span></button><div className="user-chip">{profile.full_name_ar} · {profile.role}</div></div></header>
      {showNotifications && <section className="notification-panel" aria-label="الإشعارات"><div className="notification-heading"><strong>صندوق الإشعارات</strong><button className="secondary-action" onClick={readAllNotifications} disabled={unreadCount === 0}>تحديد الكل كمقروء</button></div>{notifications.length === 0 ? <p className="muted">لا توجد إشعارات حالياً.</p> : notifications.map(item => <article className={item.is_read ? "notification-item read" : "notification-item unread"} key={item.id}><div><strong>{item.title_ar || item.title_en || item.title_fr || "إشعار"}</strong><p>{item.message || "لا توجد تفاصيل إضافية."}</p><small>{new Date(item.created_at).toLocaleString("ar")}</small></div>{!item.is_read && <button className="secondary-action" onClick={() => readNotification(item.id)}>مقروء</button>}</article>)}</section>}
      {error && <div className="alert error" role="alert">{error}</div>}
      {notice && <div className="alert success" role="status">{notice}</div>}
      {active === "dashboard" ? <>
        <div className="welcome"><h2>مرحباً، {profile.full_name_ar}</h2><p>ملخص تشغيلي مباشر لبيانات مؤسستك.</p></div>
        {summaryLoading && <div className="empty">جارٍ تحميل المؤشرات التشغيلية...</div>}
        {summary && <div className="summary-grid">
          {[
            ["المباني", summary.buildings, "▦"],
            ["المساحات", summary.spaces, "⌂"],
            ["الأصول", summary.assets, "⚙"],
            ["المستخدمون النشطون", summary.users, "♙"],
            ["طلبات الصيانة المفتوحة", summary.open_maintenance, "🔧"],
            ["أوامر العمل النشطة", summary.active_work_orders, "▤"],
            ["أصناف منخفضة المخزون", summary.low_stock_items, "▣"],
            ["عقود تنتهي خلال 30 يوماً", summary.contracts_expiring, "▧"],
          ].map(([label, value, icon]) => <article className="summary-card" key={String(label)}>
            <span>{icon}</span><small>{label}</small><strong>{Number(value).toLocaleString("ar")}</strong>
          </article>)}
        </div>}
        <div className="module-grid">{visibleModules.map(m => <button key={m.key} className="module-card" onClick={() => loadModule(m.key)}><span>{m.icon}</span><strong>{m.label}</strong><small>فتح الوحدة ←</small></button>)}</div>
        <article className="panel"><h3>حالة الاتصال</h3><p>تم تسجيل الدخول بنجاح. يتم تحميل البيانات من واجهة BINA API مباشرة عند فتح كل وحدة.</p><span className="status">الجلسة نشطة</span></article>
      </> : <>
        <div className="toolbar"><p>السجلات: <strong>{rows.length}</strong></p>
          {canCreateActive && <button onClick={() => setShowCreate(v => !v)}>{showCreate ? "إغلاق النموذج" : active === "users" ? "إضافة مستخدم" : active === "contracts" ? "إضافة عقد" : "إضافة سجل"}</button>}
          <button className="secondary" onClick={() => loadModule(active as ModuleKey)}>تحديث</button>
          <button className="secondary" onClick={exportCurrentModule} disabled={busy}>تصدير CSV</button>
        </div>
        {showCreate && <form className="form-panel" onSubmit={submitCreate}>
          <h3>{editingRow ? "تعديل السجل" : active === "users" ? "مستخدم جديد" : active === "contracts" ? "عقد جديد" : "سجل جديد"}</h3>
          {editingRow ? <div className="form-grid">{editFields[active as ModuleKey].filter(field => profile.role !== "technician" || (active === "work-orders" && ["description", "status", "actual_start", "actual_end"].includes(field)) || (active === "maintenance" && ["description", "request_status"].includes(field)) || (active === "work-order-materials" && ["quantity_used", "unit_cost"].includes(field))).map(field => {
            const dateFields = ["purchase_date", "warranty_expiry", "installation_date", "start_date", "end_date"];
            const numberFields = ["total_area", "number_of_floors", "construction_year", "floor_number", "area", "labor_cost", "material_cost", "contract_value", "quantity", "minimum_quantity", "unit_cost", "quantity_used"];
            const type = field === "password" ? "password" : field === "email" ? "email" : dateFields.includes(field) ? "date" : ["scheduled_start", "scheduled_end", "actual_start", "actual_end"].includes(field) ? "datetime-local" : numberFields.includes(field) ? "number" : "text";
            const raw = editingRow[field];
            const value = raw === null || raw === undefined ? "" : type === "date" ? String(raw).slice(0, 10) : type === "datetime-local" ? String(raw).slice(0, 16) : String(raw);
            if (field === "role") return <label key={field}>{labels[field] ?? field}<select name={field} defaultValue={value}>{profile.role === "admin" && <option value="admin">مدير نظام</option>}<option value="manager">مدير</option><option value="engineer">مهندس</option><option value="technician">فني</option><option value="staff">موظف</option><option value="viewer">مشاهد</option></select></label>;
            if (field === "preferred_language") return <label key={field}>{labels[field] ?? field}<select name={field} defaultValue={value}><option value="ar">العربية</option><option value="en">English</option><option value="fr">Français</option></select></label>;
            return <label key={field}>{labels[field] ?? field}<input name={field} type={type} defaultValue={field === "password" ? "" : value} step={numberFields.includes(field) ? "0.01" : undefined} placeholder={field === "password" ? "اتركه فارغاً دون تغيير كلمة المرور" : undefined} /></label>;
          })}</div> : active === "users" ? <>
            <label>الاسم الكامل<input name="full_name_ar" required minLength={2} /></label>
            <label>البريد الإلكتروني<input name="email" type="email" required /></label>
            <label>كلمة المرور<input name="password" type="password" required minLength={10} /></label>
            <label>رقم الهاتف<input name="phone" /></label>
            <label>الدور<select name="role" defaultValue="staff">{profile.role === "admin" && <option value="admin">مدير نظام</option>}<option value="manager">مدير</option><option value="engineer">مهندس</option><option value="technician">فني</option><option value="staff">موظف</option><option value="viewer">مشاهد</option></select></label>
            <label>اللغة<select name="preferred_language" defaultValue="ar"><option value="ar">العربية</option><option value="en">English</option><option value="fr">Français</option></select></label>
          </> : active === "contracts" ? <>
            <label>رقم العقد<input name="contract_number" required /></label><label>عنوان العقد<input name="title_ar" required /></label>
            <label>اسم المقاول<input name="contractor_name" /></label><label>تاريخ البداية<input name="start_date" type="date" /></label>
            <label>تاريخ النهاية<input name="end_date" type="date" /></label><label>قيمة العقد<input name="contract_value" type="number" min="0" step="0.01" /></label>
            <label>الحالة<select name="contract_status" defaultValue="active"><option value="active">نشط</option><option value="pending">قيد الإجراء</option><option value="expired">منتهي</option><option value="closed">مغلق</option></select></label>
          </> : active === "buildings" ? <>
            <label>رمز المبنى<input name="building_code" required /></label><label>اسم المبنى<input name="name_ar" required /></label>
            <label>المدينة<input name="city" /></label><label>عدد الطوابق<input name="number_of_floors" type="number" min="1" defaultValue="1" /></label>
            <label>نوع المبنى<input name="building_type" /></label><label>المساحة الإجمالية<input name="total_area" type="number" min="0" step="0.01" /></label>
          </> : active === "spaces" ? <>
            <label>معرّف المبنى<input name="building_id" required /></label><label>رمز المساحة<input name="space_code" required /></label>
            <label>اسم المساحة<input name="name_ar" required /></label><label>الطابق<input name="floor_number" type="number" /></label>
            <label>المساحة<input name="area" type="number" min="0" step="0.01" /></label><label>نوع المساحة<input name="space_type" /></label>
          </> : active === "assets" ? <>
            <label>رمز الأصل<input name="asset_code" required /></label><label>اسم الأصل<input name="name_ar" required /></label>
            <label>معرّف المبنى<input name="building_id" /></label><label>معرّف المساحة<input name="space_id" /></label>
            <label>التصنيف<input name="category" /></label><label>الشركة المصنعة<input name="manufacturer" /></label>
            <label>الحالة<select name="asset_status" defaultValue="operational"><option value="operational">تشغيلي</option><option value="under_maintenance">قيد الصيانة</option><option value="out_of_service">خارج الخدمة</option></select></label>
            <label>الأهمية<select name="criticality" defaultValue="medium"><option value="low">منخفضة</option><option value="medium">متوسطة</option><option value="high">عالية</option><option value="critical">حرجة</option></select></label>
          </> : active === "maintenance" ? <>
            <label>معرّف المبنى<input name="building_id" required /></label><label>معرّف الأصل<input name="asset_id" /></label>
            <label>رقم الطلب<input name="request_number" required /></label><label>عنوان الطلب<input name="title_ar" required /></label>
            <label>الأولوية<select name="priority" defaultValue="normal"><option value="low">منخفضة</option><option value="normal">عادية</option><option value="high">عالية</option><option value="urgent">عاجلة</option></select></label>
            <label>الوصف<input name="description" /></label>
          </> : active === "work-orders" ? <>
            <label>معرّف المبنى<input name="building_id" required /></label><label>رقم أمر العمل<input name="work_order_number" required /></label>
            <label>العنوان<input name="title_ar" required /></label><label>نوع العمل<input name="work_type" required /></label>
            <label>معرّف طلب الصيانة<input name="request_id" /></label><label>معرّف الأصل<input name="asset_id" /></label>
            <label>معرّف الفني<input name="assigned_to" /></label><label>الأولوية<select name="priority" defaultValue="normal"><option value="normal">عادية</option><option value="high">عالية</option><option value="urgent">عاجلة</option></select></label>
          </> : active === "inventory" ? <>
            <label>رمز الصنف<input name="item_code" required /></label><label>اسم الصنف<input name="name_ar" required /></label>
            <label>التصنيف<input name="category" /></label><label>الوحدة<input name="unit" defaultValue="piece" /></label>
            <label>الكمية<input name="quantity" type="number" min="0" step="0.01" defaultValue="0" /></label><label>حد إعادة الطلب<input name="minimum_quantity" type="number" min="0" step="0.01" defaultValue="0" /></label>
            <label>تكلفة الوحدة<input name="unit_cost" type="number" min="0" step="0.01" defaultValue="0" /></label>
          </> : <>
            <label>معرّف أمر العمل<input name="work_order_id" required /></label><label>معرّف صنف المخزون<input name="inventory_item_id" required /></label>
            <label>الكمية المستخدمة<input name="quantity_used" type="number" min="0.01" step="0.01" required /></label><label>تكلفة الوحدة<input name="unit_cost" type="number" min="0" step="0.01" defaultValue="0" /></label>
          </>}
          {error && <p className="error">{error}</p>}<button disabled={busy}>{busy ? "جارٍ الحفظ..." : editingRow ? "حفظ التعديلات" : "حفظ"}</button>{editingRow && <button type="button" className="secondary-action" onClick={() => { setEditingRow(null); setShowCreate(false); }}>إلغاء</button>}
        </form>}
        {loading ? <div className="empty">جارٍ تحميل البيانات...</div> : rows.length === 0 ? <div className="empty">لا توجد سجلات لعرضها حالياً.</div> :
          <div className="table-wrap"><table><thead><tr>{columns.map(c => <th key={c}>{labels[c] ?? c}</th>)}{((canEditActive && active !== "users") || canDeleteActive || (active === "users" && canManageUsers) || canViewAttachmentsActive) && <th>إجراءات</th>}</tr></thead><tbody>
            {rows.map((row, i) => <tr key={String(row.id ?? i)}>{columns.map(c => <td key={c}>{row[c] === null || row[c] === undefined ? "—" : typeof row[c] === "boolean" ? (row[c] ? "نعم" : "لا") : String(row[c])}</td>)}{((canEditActive && active !== "users") || canDeleteActive || (active === "users" && canManageUsers) || (canViewAttachmentsActive && (profile.role !== "technician" || (active === "work-orders" && String(row.assigned_to) === profile.id)))) && <td className="row-actions">
              {active === "users" ? <><button className="secondary-action" onClick={() => startEdit(row)}>تعديل</button><button className="secondary-action" onClick={() => toggleUser(row)}>{row.is_active ? "تعطيل" : "تفعيل"}</button></> :
                active === "contracts" ? <><button className="secondary-action" onClick={() => startEdit(row)}>تعديل</button><button className="secondary-action" onClick={() => toggleContract(row)}>{row.contract_status === "closed" ? "إعادة فتح" : "إغلاق العقد"}</button><button className="delete-row" onClick={() => deleteRow(String(row.id))}>حذف</button></> :
                (canEditActive || canDeleteActive) ? <>{canEditActive && <button className="secondary-action" onClick={() => startEdit(row)}>تعديل</button>}{canDeleteActive && <button className="delete-row" onClick={() => deleteRow(String(row.id))}>حذف</button>}</> : null}
              {canViewAttachmentsActive && (profile.role !== "technician" || (active === "work-orders" && String(row.assigned_to) === profile.id)) && <button className="secondary-action" onClick={() => openAttachments(row)}>المرفقات</button>}
            </td>}</tr>)}
          </tbody></table></div>}
        {attachmentTarget && <section className="attachment-panel">
          <div className="attachment-heading"><div><strong>مرفقات: {attachmentTarget.label}</strong><small>الملفات خاصة ومحفوظة داخل مساحة تخزين غير عامة.</small></div><button className="secondary-action" onClick={() => { setAttachmentTarget(null); setAttachmentItems([]); }}>إغلاق</button></div>
          {canUploadAttachments && <label className="attachment-upload">رفع ملف (PDF أو PNG أو JPG أو WEBP، حتى 10 MB)<input type="file" accept=".pdf,.png,.jpg,.jpeg,.webp,application/pdf,image/png,image/jpeg,image/webp" disabled={attachmentBusy} onChange={uploadSelectedAttachment} /></label>}
          {attachmentBusy && <p className="muted">جارٍ تنفيذ العملية...</p>}
          {attachmentItems.length === 0 ? <p className="muted">لا توجد مرفقات لهذا السجل.</p> : attachmentItems.map(item => <article className="attachment-item" key={item.id}><div><strong>{item.original_filename}</strong><small>{Math.ceil(item.file_size / 1024)} KB · {new Date(item.created_at).toLocaleString("ar")}</small></div><div className="row-actions"><button className="secondary-action" onClick={() => saveAttachment(item)}>تنزيل</button>{canDeleteAttachment(item) && <button className="delete-row" disabled={attachmentBusy} onClick={() => removeAttachment(item)}>حذف</button>}</div></article>)}
        </section>}
      </>}
    </section>
  </main>;
}
