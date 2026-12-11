import { ChangeEvent, FormEvent, useEffect, useMemo, useState } from "react";
import { Language, t as translate } from "./i18n";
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
  "work-orders": ["request_id", "building_id", "asset_id", "assigned_to", "work_order_number", "title_ar", "title_en", "title_fr", "description", "work_type", "priority", "status", "scheduled_start", "scheduled_end", "actual_start", "actual_end", "labor_cost", "additional_material_cost"],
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
  address: "عنوان الموقع",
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
  material_cost: "إجمالي تكلفة المواد",
  additional_material_cost: "تكلفة مواد إضافية (يدوية)",
  unit: "الوحدة",
  password: "كلمة مرور جديدة",
  building_id: "معرّف المبنى",
  space_id: "معرّف المساحة",
  manufacturer: "الشركة المصنعة",
  phone: "رقم الهاتف",
  start_date: "تاريخ البداية",
  contract_value: "قيمة العقد",
  actual_start: "بداية التنفيذ الفعلية",
  actual_end: "نهاية التنفيذ الفعلية",
  notes: "ملاحظات",
};

export default function App() {
  const [language, setLanguage] = useState<Language>(() => {
    const saved = sessionStorage.getItem("bina_language");
    return saved === "en" || saved === "fr" ? saved : "ar";
  });
  const t = (value: string) => translate(value, language);
  const cycleLanguage = () => setLanguage(current => current === "ar" ? "en" : current === "en" ? "fr" : "ar");
  useEffect(() => {
    sessionStorage.setItem("bina_language", language);
    document.documentElement.lang = language;
    document.documentElement.dir = language === "ar" ? "rtl" : "ltr";
  }, [language]);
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
      .catch(e => { if (activeRequest) setError(e instanceof Error ? e.message : t("تعذر تحميل مؤشرات لوحة التحكم")); })
      .finally(() => { if (activeRequest) setSummaryLoading(false); });
    return () => { activeRequest = false; };
  }, [token, profile?.id]);

  useEffect(() => {
    if (!token || !profile) return;
    let activeRequest = true;
    const refreshNotifications = async () => {
      await refreshNotificationCount(token);
      if (showNotifications) {
        try {
          const latest = await getNotifications(token);
          if (activeRequest) setNotifications(latest);
        } catch {
          // Keep the workspace usable if background notification refresh fails.
        }
      }
    };
    void refreshNotifications();
    const intervalId = window.setInterval(() => void refreshNotifications(), 30000);
    return () => {
      activeRequest = false;
      window.clearInterval(intervalId);
    };
  }, [token, profile?.id, showNotifications]);

  async function refreshNotificationCount(currentToken = token) {
    if (!currentToken) return;
    try { const result = await getUnreadNotificationCount(currentToken); setUnreadCount(result.unread_count); }
    catch { /* Keep the workspace usable if notification loading is unavailable. */ }
  }

  async function openNotifications() {
    setShowNotifications(value => !value);
    if (!showNotifications) {
      try { setNotifications(await getNotifications(token)); await refreshNotificationCount(token); }
      catch (e) { setError(e instanceof Error ? e.message : t("تعذر تحميل الإشعارات")); }
    }
  }

  async function readNotification(id: string) {
    try { await markNotificationRead(token, id); setNotifications(items => items.map(item => item.id === id ? { ...item, is_read: true } : item)); await refreshNotificationCount(); }
    catch (e) { setError(e instanceof Error ? e.message : t("تعذر تحديث الإشعار")); }
  }

  async function readAllNotifications() {
    try { await markAllNotificationsRead(token); setNotifications(items => items.map(item => ({ ...item, is_read: true }))); setUnreadCount(0); }
    catch (e) { setError(e instanceof Error ? e.message : t("تعذر تحديد الإشعارات كمقروءة")); }
  }

  async function exportCurrentModule() {
    if (active === "dashboard") return;
    setBusy(true); setError("");
    try {
      const blob = await exportModuleCsv(token, active);
      const url = URL.createObjectURL(blob); const link = document.createElement("a");
      link.href = url; link.download = `bina-${active}.csv`; document.body.appendChild(link); link.click(); link.remove(); URL.revokeObjectURL(url);
      setNotice(t("تم تجهيز ملف CSV للتنزيل."));
    } catch (e) { setError(e instanceof Error ? e.message : t("تعذر تصدير التقرير")); }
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
    catch (e) { setError(e instanceof Error ? e.message : t("تعذر تحميل المرفقات")); setAttachmentItems([]); }
    finally { setAttachmentBusy(false); }
  }

  async function uploadSelectedAttachment(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file || !attachmentTarget) return;
    setAttachmentBusy(true); setError("");
    try {
      await uploadAttachment(token, attachmentTarget.type, attachmentTarget.id, file);
      setAttachmentItems(await getAttachments(token, attachmentTarget.type, attachmentTarget.id));
      setNotice(t("تم رفع المرفق بنجاح."));
    } catch (e) { setError(e instanceof Error ? e.message : t("تعذر رفع المرفق")); }
    finally { setAttachmentBusy(false); event.target.value = ""; }
  }

  async function saveAttachment(item: AttachmentItem) {
    try { const blob = await downloadAttachment(token, item.id); const url = URL.createObjectURL(blob); const link = document.createElement("a"); link.href = url; link.download = item.original_filename; document.body.appendChild(link); link.click(); link.remove(); URL.revokeObjectURL(url); }
    catch (e) { setError(e instanceof Error ? e.message : t("تعذر تنزيل المرفق")); }
  }

  async function removeAttachment(item: AttachmentItem) {
    if (!attachmentTarget || !window.confirm(t("هل تريد حذف هذا المرفق؟"))) return;
    setAttachmentBusy(true);
    try { await deleteAttachment(token, item.id); setAttachmentItems(items => items.filter(entry => entry.id !== item.id)); setNotice(t("تم حذف المرفق.")); }
    catch (e) { setError(e instanceof Error ? e.message : t("تعذر حذف المرفق")); }
    finally { setAttachmentBusy(false); }
  }

  async function loadModule(key: ModuleKey, currentToken = token, currentProfile = profile) {
    if (!currentProfile) return;
    setActive(key); setLoading(true); setError(""); setNotice(""); setEditingRow(null); setShowCreate(false); setAttachmentTarget(null); setAttachmentItems([]);
    try { setRows(await getModuleData(currentToken, currentProfile.organization_id, key)); }
    catch (e) { setRows([]); setError(e instanceof Error ? e.message : t("تعذر تحميل البيانات")); }
    finally { setLoading(false); }
  }

  async function submitLogin(event: FormEvent) {
    event.preventDefault(); setError(""); setBusy(true);
    try {
      const result = await login(organizationCode, email, password);
      sessionStorage.setItem("bina_token", result.access_token);
      setProfile(result.user); setToken(result.access_token);
    } catch (e) { setError(e instanceof Error ? e.message : t("حدث خطأ غير متوقع")); }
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
          const updatePayload = profile.role === "technician" || active === "work-order-materials" ? data : { ...editingRow, ...data };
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
      const message = editingRow ? t("تم تحديث السجل بنجاح.") : active === "users" ? t("تم إنشاء المستخدم بنجاح.") : active === "contracts" ? t("تم إنشاء العقد بنجاح.") : t("تم إنشاء السجل بنجاح.");
      setShowCreate(false); setEditingRow(null);
      await loadModule(active as ModuleKey);
      setNotice(message);
    } catch (e) { setError(e instanceof Error ? e.message : t("تعذر حفظ البيانات")); }
    finally { setBusy(false); }
  }

  async function deleteRow(id: string) {
    if (!window.confirm(t("هل تريد حذف هذا السجل؟ قد يُرفض الحذف إذا كان مرتبطاً بسجلات أخرى."))) return;
    setError(""); setNotice("");
    try {
      await deleteModule(token, active as ModuleKey, id);
      await loadModule(active as ModuleKey);
      setNotice(t("تم حذف السجل."));
    } catch (e) { setError(e instanceof Error ? e.message : t("تعذر حذف السجل")); }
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
      setNotice(nextActive ? t("تم تفعيل المستخدم.") : t("تم تعطيل المستخدم."));
    } catch (e) { setError(e instanceof Error ? e.message : t("تعذر تحديث المستخدم")); }
  }

  async function toggleContract(row: Record<string, unknown>) {
    const id = String(row.id);
    const nextStatus = row.contract_status === "closed" ? "active" : "closed";
    setError("");
    try {
      await updateContract(token, id, { contract_status: nextStatus });
      await loadModule("contracts");
      setNotice(nextStatus === "closed" ? t("تم إغلاق العقد.") : t("تم إعادة فتح العقد."));
    } catch (e) { setError(e instanceof Error ? e.message : t("تعذر تحديث العقد")); }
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
    <main className="login-shell" dir={language === "ar" ? "rtl" : "ltr"} lang={language}><section className="login-card">
      <div className="language-switch-wrap"><button type="button" className="secondary-action language-switch" onClick={cycleLanguage}>{language === "ar" ? "English" : language === "en" ? "Français" : "العربية"}</button></div><div className="brand-mark">B</div><p className="eyebrow">BINA PLATFORM</p>
      <h1>{t("مرحباً بعودتك")}</h1><p className="muted">{t("منصة إدارة وتشغيل وصيانة المرافق")}</p>
      <form onSubmit={submitLogin}>
        <label>{t("رمز المؤسسة")}<input required value={organizationCode} onChange={e => setOrganizationCode(e.target.value)} autoComplete="organization" /></label>
        <label>{t("البريد الإلكتروني")}<input type="email" required value={email} onChange={e => setEmail(e.target.value)} autoComplete="username" /></label>
        <label>{t("كلمة المرور")}<input type="password" required value={password} onChange={e => setPassword(e.target.value)} autoComplete="current-password" /></label>
        {error && <p className="error" role="alert">{t(error)}</p>}
        <button disabled={busy}>{busy ? t("جارٍ تسجيل الدخول...") : t("تسجيل الدخول")}</button>
      </form><small>{t("يتم إنشاء المؤسسة والمدير الأول عبر إجراء التهيئة الأولية الآمن.")}</small>
    </section></main>
  );

  const activeLabel = t(modules.find(m => m.key === active)?.label ?? "لوحة التحكم");
  const columns = active === "dashboard" ? [] : titles[active as ModuleKey];

  return <main className="app-shell" dir={language === "ar" ? "rtl" : "ltr"} lang={language}>
    <aside className="sidebar">
      <div className="brand"><span className="brand-mark small">B</span><strong>BINA</strong></div>
      <nav>
        <button className={active === "dashboard" ? "nav-item active" : "nav-item"} onClick={() => { setActive("dashboard"); setRows([]); setError(""); }}>{t("▦　لوحة التحكم")}</button>
        {visibleModules.map(m => <button key={m.key} className={active === m.key ? "nav-item active" : "nav-item"} onClick={() => loadModule(m.key)}>{m.icon}　{t(m.label)}</button>)}
      </nav>
      <button className="logout" onClick={() => { sessionStorage.removeItem("bina_token"); setToken(""); setProfile(null); setRows([]); }}>{t("تسجيل الخروج")}</button>
    </aside>
    <section className="workspace">
      <header><div><p className="eyebrow">{t("مساحة العمل")}</p><h1>{active === "dashboard" ? t("لوحة التحكم") : activeLabel}</h1></div><div className="header-actions"><button type="button" className="secondary-action language-switch" onClick={cycleLanguage}>{language === "ar" ? "English" : language === "en" ? "Français" : "العربية"}</button><button className="notification-toggle" onClick={openNotifications} aria-expanded={showNotifications}>{t("الإشعارات")} <span>{unreadCount}</span></button><div className="user-chip">{(language === "ar" ? profile.full_name_ar : profile.full_name_en || profile.full_name_ar)} · {t(({ admin: "مدير نظام", manager: "مدير", engineer: "مهندس", technician: "فني", staff: "موظف", viewer: "مشاهد" } as Record<string, string>)[profile.role] ?? profile.role)}</div></div></header>
      {showNotifications && <section className="notification-panel" aria-label={t("الإشعارات")}><div className="notification-heading"><strong>{t("صندوق الإشعارات")}</strong><button className="secondary-action" onClick={readAllNotifications} disabled={unreadCount === 0}>{t("تحديد الكل كمقروء")}</button></div>{notifications.length === 0 ? <p className="muted">{t("لا توجد إشعارات حالياً.")}</p> : notifications.map(item => <article className={item.is_read ? "notification-item read" : "notification-item unread"} key={item.id}><div><strong>{(language === "ar" ? item.title_ar : language === "en" ? item.title_en : item.title_fr) || item.title_ar || t("إشعار")}</strong><p>{(language === "ar" ? item.message : language === "en" ? item.message_en : item.message_fr) || item.message || t("لا توجد تفاصيل إضافية.")}</p><small>{new Date(item.created_at).toLocaleString(language === "ar" ? "ar" : language === "fr" ? "fr-FR" : "en-US")}</small></div>{!item.is_read && <button className="secondary-action" onClick={() => readNotification(item.id)}>{t("مقروء")}</button>}</article>)}</section>}
      {error && <div className="alert error" role="alert">{t(error)}</div>}
      {notice && <div className="alert success" role="status">{notice}</div>}
      {active === "dashboard" ? <>
        <div className="welcome"><h2>{t("مرحباً،")} {(language === "ar" ? profile.full_name_ar : profile.full_name_en || profile.full_name_ar)}</h2><p>{t("ملخص تشغيلي مباشر لبيانات مؤسستك.")}</p></div>
        {summaryLoading && <div className="empty">{t("جارٍ تحميل المؤشرات التشغيلية...")}</div>}
        {summary && <div className="summary-grid">
          {[
            [t("المباني"), summary.buildings, "▦"],
            [t("المساحات"), summary.spaces, "⌂"],
            [t("الأصول"), summary.assets, "⚙"],
            [t("المستخدمون النشطون"), summary.users, "♙"],
            [t("طلبات الصيانة المفتوحة"), summary.open_maintenance, "🔧"],
            [t("أوامر العمل النشطة"), summary.active_work_orders, "▤"],
            [t("أصناف منخفضة المخزون"), summary.low_stock_items, "▣"],
            [t("عقود تنتهي خلال 30 يوماً"), summary.contracts_expiring, "▧"],
          ].map(([label, value, icon]) => <article className="summary-card" key={String(label)}>
            <span>{icon}</span><small>{label}</small><strong>{Number(value).toLocaleString(language === "ar" ? "ar" : language === "fr" ? "fr-FR" : "en-US")}</strong>
          </article>)}
        </div>}
        <div className="module-grid">{visibleModules.map(m => <button key={m.key} className="module-card" onClick={() => loadModule(m.key)}><span>{m.icon}</span><strong>{t(m.label)}</strong><small>{t("فتح الوحدة ←")}</small></button>)}</div>
        <article className="panel"><h3>{t("حالة الاتصال")}</h3><p>{t("تم تسجيل الدخول بنجاح. يتم تحميل البيانات من واجهة BINA API مباشرة عند فتح كل وحدة.")}</p><span className="status">{t("الجلسة نشطة")}</span></article>
      </> : <>
        <div className="toolbar"><p>{t("السجلات:")} <strong>{rows.length}</strong></p>
          {canCreateActive && <button onClick={() => setShowCreate(v => !v)}>{showCreate ? t("إغلاق النموذج") : active === "users" ? t("إضافة مستخدم") : active === "contracts" ? t("إضافة عقد") : t("إضافة سجل")}</button>}
          <button className="secondary" onClick={() => loadModule(active as ModuleKey)}>{t("تحديث")}</button>
          <button className="secondary" onClick={exportCurrentModule} disabled={busy}>{t("تصدير CSV")}</button>
        </div>
        {showCreate && <form className="form-panel" onSubmit={submitCreate}>
          <h3>{editingRow ? t("تعديل السجل") : active === "users" ? t("مستخدم جديد") : active === "contracts" ? t("عقد جديد") : t("سجل جديد")}</h3>
          {editingRow ? <div className="form-grid">{editFields[active as ModuleKey].filter(field => profile.role !== "technician" || (active === "work-orders" && ["description", "status", "actual_start", "actual_end"].includes(field)) || (active === "maintenance" && ["description", "request_status"].includes(field)) || (active === "work-order-materials" && ["quantity_used", "unit_cost"].includes(field))).map(field => {
            const dateFields = ["purchase_date", "warranty_expiry", "installation_date", "start_date", "end_date"];
            const numberFields = ["total_area", "number_of_floors", "construction_year", "floor_number", "area", "labor_cost", "material_cost", "additional_material_cost", "contract_value", "quantity", "minimum_quantity", "unit_cost", "quantity_used"];
            const type = field === "password" ? "password" : field === "email" ? "email" : dateFields.includes(field) ? "date" : ["scheduled_start", "scheduled_end", "actual_start", "actual_end"].includes(field) ? "datetime-local" : numberFields.includes(field) ? "number" : "text";
            const raw = editingRow[field];
            const value = raw === null || raw === undefined ? "" : type === "date" ? String(raw).slice(0, 10) : type === "datetime-local" ? String(raw).slice(0, 16) : String(raw);
            if (field === "role") return <label key={field}>{labels[field] ?? field}<select name={field} defaultValue={value}>{profile.role === "admin" && <option value="admin">{t("مدير نظام")}</option>}<option value="manager">{t("مدير")}</option><option value="engineer">{t("مهندس")}</option><option value="technician">{t("فني")}</option><option value="staff">{t("موظف")}</option><option value="viewer">{t("مشاهد")}</option></select></label>;
            if (field === "preferred_language") return <label key={field}>{labels[field] ?? field}<select name={field} defaultValue={value}><option value="ar">{t("العربية")}</option><option value="en">English</option><option value="fr">Français</option></select></label>;
            return <label key={field}>{labels[field] ?? field}<input name={field} type={type} defaultValue={field === "password" ? "" : value} step={numberFields.includes(field) ? "0.01" : undefined} placeholder={field === "password" ? t("اتركه فارغاً دون تغيير كلمة المرور") : undefined} /></label>;
          })}</div> : active === "users" ? <>
            <label>{t("الاسم الكامل")}<input name="full_name_ar" required minLength={2} /></label><label>{t("الاسم بالإنجليزية")}<input name="full_name_en" /></label>
            <label>{t("البريد الإلكتروني")}<input name="email" type="email" required /></label>
            <label>{t("كلمة المرور")}<input name="password" type="password" required minLength={10} /></label>
            <label>{t("رقم الهاتف")}<input name="phone" /></label>
            <label>{t("الدور")}<select name="role" defaultValue="staff">{profile.role === "admin" && <option value="admin">{t("مدير نظام")}</option>}<option value="manager">{t("مدير")}</option><option value="engineer">{t("مهندس")}</option><option value="technician">{t("فني")}</option><option value="staff">{t("موظف")}</option><option value="viewer">{t("مشاهد")}</option></select></label>
            <label>{t("اللغة")}<select name="preferred_language" defaultValue="ar"><option value="ar">{t("العربية")}</option><option value="en">English</option><option value="fr">Français</option></select></label>
          </> : active === "contracts" ? <>
            <label>{t("رقم العقد")}<input name="contract_number" required /></label><label>{t("عنوان العقد")}<input name="title_ar" required /></label>
            <label>{t("اسم المقاول")}<input name="contractor_name" /></label><label>{t("تاريخ البداية")}<input name="start_date" type="date" /></label>
            <label>{t("تاريخ النهاية")}<input name="end_date" type="date" /></label><label>{t("قيمة العقد")}<input name="contract_value" type="number" min="0" step="0.01" /></label>
            <label>{t("الحالة")}<select name="contract_status" defaultValue="active"><option value="active">{t("نشط")}</option><option value="pending">{t("قيد الإجراء")}</option><option value="expired">{t("منتهي")}</option><option value="closed">{t("مغلق")}</option></select></label>
          </> : active === "buildings" ? <>
            <label>{t("رمز المبنى")}<input name="building_code" required /></label><label>{t("اسم المبنى")}<input name="name_ar" required /></label>
            <label>{t("المدينة")}<input name="city" /></label><label>{t("عدد الطوابق")}<input name="number_of_floors" type="number" min="1" defaultValue="1" /></label>
            <label>{t("نوع المبنى")}<input name="building_type" /></label><label>{t("المساحة الإجمالية")}<input name="total_area" type="number" min="0" step="0.01" /></label>
          </> : active === "spaces" ? <>
            <label>{t("معرّف المبنى")}<input name="building_id" required /></label><label>{t("رمز المساحة")}<input name="space_code" required /></label>
            <label>{t("اسم المساحة")}<input name="name_ar" required /></label><label>{t("الطابق")}<input name="floor_number" type="number" /></label>
            <label>{t("المساحة")}<input name="area" type="number" min="0" step="0.01" /></label><label>{t("نوع المساحة")}<input name="space_type" /></label>
          </> : active === "assets" ? <>
            <label>{t("رمز الأصل")}<input name="asset_code" required /></label><label>{t("اسم الأصل")}<input name="name_ar" required /></label>
            <label>{t("معرّف المبنى")}<input name="building_id" /></label><label>{t("معرّف المساحة")}<input name="space_id" /></label>
            <label>{t("التصنيف")}<input name="category" /></label><label>{t("الشركة المصنعة")}<input name="manufacturer" /></label>
            <label>{t("الحالة")}<select name="asset_status" defaultValue="operational"><option value="operational">{t("تشغيلي")}</option><option value="under_maintenance">{t("قيد الصيانة")}</option><option value="out_of_service">{t("خارج الخدمة")}</option></select></label>
            <label>{t("الأهمية")}<select name="criticality" defaultValue="medium"><option value="low">{t("منخفضة")}</option><option value="medium">{t("متوسطة")}</option><option value="high">{t("عالية")}</option><option value="critical">{t("حرجة")}</option></select></label>
          </> : active === "maintenance" ? <>
            <label>{t("معرّف المبنى")}<input name="building_id" required /></label><label>{t("معرّف الأصل")}<input name="asset_id" /></label>
            <label>{t("رقم الطلب")}<input name="request_number" required /></label><label>{t("عنوان الطلب")}<input name="title_ar" required /></label>
            <label>{t("الأولوية")}<select name="priority" defaultValue="normal"><option value="low">{t("منخفضة")}</option><option value="normal">{t("عادية")}</option><option value="high">{t("عالية")}</option><option value="urgent">{t("عاجلة")}</option></select></label>
            <label>{t("الوصف")}<input name="description" /></label>
          </> : active === "work-orders" ? <>
            <label>{t("معرّف المبنى")}<input name="building_id" required /></label><label>{t("رقم أمر العمل")}<input name="work_order_number" required /></label>
            <label>{t("العنوان")}<input name="title_ar" required /></label><label>{t("نوع العمل")}<input name="work_type" required /></label>
            <label>{t("معرّف طلب الصيانة")}<input name="request_id" /></label><label>{t("معرّف الأصل")}<input name="asset_id" /></label>
            <label>{t("معرّف الفني")}<input name="assigned_to" /></label><label>{t("الأولوية")}<select name="priority" defaultValue="normal"><option value="normal">{t("عادية")}</option><option value="high">{t("عالية")}</option><option value="urgent">{t("عاجلة")}</option></select></label>
          </> : active === "inventory" ? <>
            <label>{t("رمز الصنف")}<input name="item_code" required /></label><label>{t("اسم الصنف")}<input name="name_ar" required /></label>
            <label>{t("التصنيف")}<input name="category" /></label><label>{t("الوحدة")}<input name="unit" defaultValue="piece" /></label>
            <label>{t("الكمية")}<input name="quantity" type="number" min="0" step="0.01" defaultValue="0" /></label><label>{t("حد إعادة الطلب")}<input name="minimum_quantity" type="number" min="0" step="0.01" defaultValue="0" /></label>
            <label>{t("تكلفة الوحدة")}<input name="unit_cost" type="number" min="0" step="0.01" defaultValue="0" /></label>
          </> : <>
            <label>{t("معرّف أمر العمل")}<input name="work_order_id" required /></label><label>{t("معرّف صنف المخزون")}<input name="inventory_item_id" required /></label>
            <label>{t("الكمية المستخدمة")}<input name="quantity_used" type="number" min="0.01" step="0.01" required /></label><label>{t("تكلفة الوحدة")}<input name="unit_cost" type="number" min="0" step="0.01" defaultValue="0" /></label>
          </>}
          {error && <p className="error">{t(error)}</p>}<button disabled={busy}>{busy ? t("جارٍ الحفظ...") : editingRow ? t("حفظ التعديلات") : t("حفظ")}</button>{editingRow && <button type="button" className="secondary-action" onClick={() => { setEditingRow(null); setShowCreate(false); }}>{t("إلغاء")}</button>}
        </form>}
        {loading ? <div className="empty">{t("جارٍ تحميل البيانات...")}</div> : rows.length === 0 ? <div className="empty">{t("لا توجد سجلات لعرضها حالياً.")}</div> :
          <div className="table-wrap"><table><thead><tr>{columns.map(c => <th key={c}>{t(labels[c] ?? c)}</th>)}{((canEditActive && active !== "users") || canDeleteActive || (active === "users" && canManageUsers) || canViewAttachmentsActive) && <th>{t("إجراءات")}</th>}</tr></thead><tbody>
            {rows.map((row, i) => <tr key={String(row.id ?? i)}>{columns.map(c => <td key={c}>{(() => { const localizedField = c === "name_ar" ? (language === "en" ? "name_en" : language === "fr" ? "name_fr" : "name_ar") : c === "title_ar" ? (language === "en" ? "title_en" : language === "fr" ? "title_fr" : "title_ar") : c === "full_name_ar" ? (language === "en" || language === "fr" ? "full_name_en" : "full_name_ar") : c; const value = row[localizedField] ?? row[c]; return value === null || value === undefined ? "—" : typeof value === "boolean" ? (value ? t("نعم") : t("لا")) : t(String(value)); })()}</td>)}{((canEditActive && active !== "users") || canDeleteActive || (active === "users" && canManageUsers) || (canViewAttachmentsActive && (profile.role !== "technician" || (active === "work-orders" && String(row.assigned_to) === profile.id)))) && <td className="row-actions">
              {active === "users" ? <><button className="secondary-action" onClick={() => startEdit(row)}>{t("تعديل")}</button><button className="secondary-action" onClick={() => toggleUser(row)}>{row.is_active ? t("تعطيل") : t("تفعيل")}</button></> :
                active === "contracts" ? <><button className="secondary-action" onClick={() => startEdit(row)}>{t("تعديل")}</button><button className="secondary-action" onClick={() => toggleContract(row)}>{row.contract_status === "closed" ? t("إعادة فتح") : t("إغلاق العقد")}</button><button className="delete-row" onClick={() => deleteRow(String(row.id))}>{t("حذف")}</button></> :
                (canEditActive || canDeleteActive) ? <>{canEditActive && <button className="secondary-action" onClick={() => startEdit(row)}>{t("تعديل")}</button>}{canDeleteActive && <button className="delete-row" onClick={() => deleteRow(String(row.id))}>{t("حذف")}</button>}</> : null}
              {canViewAttachmentsActive && (profile.role !== "technician" || (active === "work-orders" && String(row.assigned_to) === profile.id)) && <button className="secondary-action" onClick={() => openAttachments(row)}>{t("المرفقات")}</button>}
            </td>}</tr>)}
          </tbody></table></div>}
        {attachmentTarget && <section className="attachment-panel">
          <div className="attachment-heading"><div><strong>{t("مرفقات:")} {attachmentTarget.label}</strong><small>{t("الملفات خاصة ومحفوظة داخل مساحة تخزين غير عامة.")}</small></div><button className="secondary-action" onClick={() => { setAttachmentTarget(null); setAttachmentItems([]); }}>{t("إغلاق")}</button></div>
          {canUploadAttachments && <label className="attachment-upload">{t("رفع ملف (PDF أو PNG أو JPG أو WEBP، حتى 10 MB)")}<input type="file" accept=".pdf,.png,.jpg,.jpeg,.webp,application/pdf,image/png,image/jpeg,image/webp" disabled={attachmentBusy} onChange={uploadSelectedAttachment} /></label>}
          {attachmentBusy && <p className="muted">{t("جارٍ تنفيذ العملية...")}</p>}
          {attachmentItems.length === 0 ? <p className="muted">{t("لا توجد مرفقات لهذا السجل.")}</p> : attachmentItems.map(item => <article className="attachment-item" key={item.id}><div><strong>{item.original_filename}</strong><small>{Math.ceil(item.file_size / 1024)} KB · {new Date(item.created_at).toLocaleString(language === "ar" ? "ar" : language === "fr" ? "fr-FR" : "en-US")}</small></div><div className="row-actions"><button className="secondary-action" onClick={() => saveAttachment(item)}>{t("تنزيل")}</button>{canDeleteAttachment(item) && <button className="delete-row" disabled={attachmentBusy} onClick={() => removeAttachment(item)}>{t("حذف")}</button>}</div></article>)}
        </section>}
      </>}
    </section>
  </main>;
}
