export type Language = "ar" | "en" | "fr";

const translations: Record<string, { en: string; fr: string }> = {
  "المباني": {
    "en": "Buildings",
    "fr": "Bâtiments"
  },
  "المساحات": {
    "en": "Spaces",
    "fr": "Espaces"
  },
  "الأصول": {
    "en": "Assets",
    "fr": "Équipements"
  },
  "طلبات الصيانة": {
    "en": "Maintenance Requests",
    "fr": "Demandes de maintenance"
  },
  "أوامر العمل": {
    "en": "Work Orders",
    "fr": "Ordres de travail"
  },
  "المخزون": {
    "en": "Inventory",
    "fr": "Stocks"
  },
  "العقود": {
    "en": "Contracts",
    "fr": "Contrats"
  },
  "مواد أوامر العمل": {
    "en": "Work Order Materials",
    "fr": "Matériaux des ordres"
  },
  "سجل التدقيق": {
    "en": "Audit Log",
    "fr": "Journal d’audit"
  },
  "المستخدمون": {
    "en": "Users",
    "fr": "Utilisateurs"
  },
  "رمز المبنى": {
    "en": "Building Code",
    "fr": "Code du bâtiment"
  },
  "الاسم": {
    "en": "Name",
    "fr": "Nom"
  },
  "المدينة": {
    "en": "City",
    "fr": "Ville"
  },
  "الطوابق": {
    "en": "Floors",
    "fr": "Étages"
  },
  "الحالة التشغيلية": {
    "en": "Operational Status",
    "fr": "État opérationnel"
  },
  "رمز المساحة": {
    "en": "Space Code",
    "fr": "Code de l’espace"
  },
  "نوع المساحة": {
    "en": "Space Type",
    "fr": "Type d’espace"
  },
  "الطابق": {
    "en": "Floor",
    "fr": "Étage"
  },
  "المساحة": {
    "en": "Area",
    "fr": "Surface"
  },
  "رمز الأصل": {
    "en": "Asset Code",
    "fr": "Code équipement"
  },
  "التصنيف": {
    "en": "Category",
    "fr": "Catégorie"
  },
  "حالة الأصل": {
    "en": "Asset Status",
    "fr": "État de l’équipement"
  },
  "الأهمية": {
    "en": "Criticality",
    "fr": "Criticité"
  },
  "رقم الطلب": {
    "en": "Request Number",
    "fr": "N° de demande"
  },
  "العنوان": {
    "en": "Title",
    "fr": "Titre"
  },
  "الأولوية": {
    "en": "Priority",
    "fr": "Priorité"
  },
  "حالة الطلب": {
    "en": "Request Status",
    "fr": "État de la demande"
  },
  "تاريخ الطلب": {
    "en": "Request Date",
    "fr": "Date de demande"
  },
  "رقم أمر العمل": {
    "en": "Work Order Number",
    "fr": "N° d’ordre de travail"
  },
  "نوع العمل": {
    "en": "Work Type",
    "fr": "Type de travail"
  },
  "الحالة": {
    "en": "Status",
    "fr": "Statut"
  },
  "العملية": {
    "en": "Action",
    "fr": "Action"
  },
  "نوع السجل": {
    "en": "Record Type",
    "fr": "Type d’enregistrement"
  },
  "معرّف السجل": {
    "en": "Record ID",
    "fr": "ID de l’enregistrement"
  },
  "معرّف المستخدم": {
    "en": "User ID",
    "fr": "ID utilisateur"
  },
  "معرّف أمر العمل": {
    "en": "Work Order ID",
    "fr": "ID de l’ordre de travail"
  },
  "معرّف الصنف": {
    "en": "Item ID",
    "fr": "ID de l’article"
  },
  "الكمية المستخدمة": {
    "en": "Quantity Used",
    "fr": "Quantité utilisée"
  },
  "تاريخ الإنشاء": {
    "en": "Created At",
    "fr": "Date de création"
  },
  "رمز الصنف": {
    "en": "Item Code",
    "fr": "Code article"
  },
  "الكمية": {
    "en": "Quantity",
    "fr": "Quantité"
  },
  "حد إعادة الطلب": {
    "en": "Reorder Level",
    "fr": "Seuil de réapprovisionnement"
  },
  "تكلفة الوحدة": {
    "en": "Unit Cost",
    "fr": "Coût unitaire"
  },
  "إجمالي تكلفة المواد": {
    "en": "Total Material Cost",
    "fr": "Coût total des matériaux"
  },
  "تكلفة مواد إضافية (يدوية)": {
    "en": "Additional Manual Material Cost",
    "fr": "Coût supplémentaire des matériaux (manuel)"
  },
  "رقم العقد": {
    "en": "Contract Number",
    "fr": "N° de contrat"
  },
  "المقاول": {
    "en": "Contractor",
    "fr": "Prestataire"
  },
  "حالة العقد": {
    "en": "Contract Status",
    "fr": "État du contrat"
  },
  "تاريخ الانتهاء": {
    "en": "End Date",
    "fr": "Date de fin"
  },
  "اسم المستخدم": {
    "en": "User Name",
    "fr": "Nom d’utilisateur"
  },
  "البريد الإلكتروني": {
    "en": "Email",
    "fr": "E-mail"
  },
  "الدور": {
    "en": "Role",
    "fr": "Rôle"
  },
  "اللغة": {
    "en": "Language",
    "fr": "Langue"
  },
  "نشط": {
    "en": "Active",
    "fr": "Actif"
  },
  "الاسم بالإنجليزية": {
    "en": "Name in English",
    "fr": "Nom en anglais"
  },
  "الاسم بالفرنسية": {
    "en": "Name in French",
    "fr": "Nom en français"
  },
  "نوع المبنى": {
    "en": "Building Type",
    "fr": "Type de bâtiment"
  },
  "الدولة": {
    "en": "Country",
    "fr": "Pays"
  },
  "المساحة الإجمالية": {
    "en": "Total Area",
    "fr": "Surface totale"
  },
  "سنة الإنشاء": {
    "en": "Construction Year",
    "fr": "Année de construction"
  },
  "المساحة الرئيسية": {
    "en": "Parent Space",
    "fr": "Espace parent"
  },
  "الطراز": {
    "en": "Model",
    "fr": "Modèle"
  },
  "الرقم التسلسلي": {
    "en": "Serial Number",
    "fr": "Numéro de série"
  },
  "تاريخ الشراء": {
    "en": "Purchase Date",
    "fr": "Date d’achat"
  },
  "انتهاء الضمان": {
    "en": "Warranty Expiry",
    "fr": "Fin de garantie"
  },
  "تاريخ التركيب": {
    "en": "Installation Date",
    "fr": "Date d’installation"
  },
  "مقدم الطلب": {
    "en": "Requester",
    "fr": "Demandeur"
  },
  "العنوان بالإنجليزية": {
    "en": "Title in English",
    "fr": "Titre en anglais"
  },
  "العنوان بالفرنسية": {
    "en": "Title in French",
    "fr": "Titre en français"
  },
  "الوصف": {
    "en": "Description",
    "fr": "Description"
  },
  "الفني المسؤول": {
    "en": "Assigned Technician",
    "fr": "Technicien affecté"
  },
  "بداية الجدولة": {
    "en": "Scheduled Start",
    "fr": "Début planifié"
  },
  "نهاية الجدولة": {
    "en": "Scheduled End",
    "fr": "Fin planifiée"
  },
  "تكلفة العمالة": {
    "en": "Labor Cost",
    "fr": "Coût de main-d’œuvre"
  },
  "تكلفة المواد": {
    "en": "Material Cost",
    "fr": "Coût des matériaux"
  },
  "الوحدة": {
    "en": "Unit",
    "fr": "Unité"
  },
  "كلمة مرور جديدة": {
    "en": "New Password",
    "fr": "Nouveau mot de passe"
  },
  "ملاحظات": {
    "en": "Notes",
    "fr": "Remarques"
  },
  "تعذر تحميل مؤشرات لوحة التحكم": {
    "en": "Could not load dashboard metrics",
    "fr": "Impossible de charger les indicateurs"
  },
  "تعذر تحميل الإشعارات": {
    "en": "Could not load notifications",
    "fr": "Impossible de charger les notifications"
  },
  "تعذر تحديث الإشعار": {
    "en": "Could not update notification",
    "fr": "Impossible de mettre à jour la notification"
  },
  "تعذر تحديد الإشعارات كمقروءة": {
    "en": "Could not mark notifications as read",
    "fr": "Impossible de marquer les notifications comme lues"
  },
  "تم تجهيز ملف CSV للتنزيل.": {
    "en": "CSV file is ready to download.",
    "fr": "Le fichier CSV est prêt à être téléchargé."
  },
  "تعذر تصدير التقرير": {
    "en": "Could not export report",
    "fr": "Impossible d’exporter le rapport"
  },
  "تعذر تحميل المرفقات": {
    "en": "Could not load attachments",
    "fr": "Impossible de charger les pièces jointes"
  },
  "تم رفع المرفق بنجاح.": {
    "en": "Attachment uploaded successfully.",
    "fr": "Pièce jointe téléversée avec succès."
  },
  "تعذر رفع المرفق": {
    "en": "Could not upload attachment",
    "fr": "Impossible de téléverser la pièce jointe"
  },
  "تعذر تنزيل المرفق": {
    "en": "Could not download attachment",
    "fr": "Impossible de télécharger la pièce jointe"
  },
  "هل تريد حذف هذا المرفق؟": {
    "en": "Delete this attachment?",
    "fr": "Supprimer cette pièce jointe ?"
  },
  "تم حذف المرفق.": {
    "en": "Attachment deleted.",
    "fr": "Pièce jointe supprimée."
  },
  "تعذر حذف المرفق": {
    "en": "Could not delete attachment",
    "fr": "Impossible de supprimer la pièce jointe"
  },
  "تعذر تحميل البيانات": {
    "en": "Could not load data",
    "fr": "Impossible de charger les données"
  },
  "حدث خطأ غير متوقع": {
    "en": "An unexpected error occurred",
    "fr": "Une erreur inattendue s’est produite"
  },
  "تم تحديث السجل بنجاح.": {
    "en": "Record updated successfully.",
    "fr": "Enregistrement mis à jour."
  },
  "تم إنشاء المستخدم بنجاح.": {
    "en": "User created successfully.",
    "fr": "Utilisateur créé avec succès."
  },
  "تم إنشاء العقد بنجاح.": {
    "en": "Contract created successfully.",
    "fr": "Contrat créé avec succès."
  },
  "تم إنشاء السجل بنجاح.": {
    "en": "Record created successfully.",
    "fr": "Enregistrement créé avec succès."
  },
  "تعذر حفظ البيانات": {
    "en": "Could not save data",
    "fr": "Impossible d’enregistrer les données"
  },
  "هل تريد حذف هذا السجل؟ قد يُرفض الحذف إذا كان مرتبطاً بسجلات أخرى.": {
    "en": "Delete this record? Deletion may be blocked if it is linked to other records.",
    "fr": "Supprimer cet enregistrement ? La suppression peut être refusée s’il est lié à d’autres enregistrements."
  },
  "تم حذف السجل.": {
    "en": "Record deleted.",
    "fr": "Enregistrement supprimé."
  },
  "تعذر حذف السجل": {
    "en": "Could not delete record",
    "fr": "Impossible de supprimer l’enregistrement"
  },
  "تم تفعيل المستخدم.": {
    "en": "User activated.",
    "fr": "Utilisateur activé."
  },
  "تم تعطيل المستخدم.": {
    "en": "User deactivated.",
    "fr": "Utilisateur désactivé."
  },
  "تعذر تحديث المستخدم": {
    "en": "Could not update user",
    "fr": "Impossible de mettre à jour l’utilisateur"
  },
  "تم إغلاق العقد.": {
    "en": "Contract closed.",
    "fr": "Contrat clôturé."
  },
  "تم إعادة فتح العقد.": {
    "en": "Contract reopened.",
    "fr": "Contrat rouvert."
  },
  "تعذر تحديث العقد": {
    "en": "Could not update contract",
    "fr": "Impossible de mettre à jour le contrat"
  },
  "جارٍ تسجيل الدخول...": {
    "en": "Signing in…",
    "fr": "Connexion…"
  },
  "تسجيل الدخول": {
    "en": "Sign in",
    "fr": "Se connecter"
  },
  "لوحة التحكم": {
    "en": "Dashboard",
    "fr": "Tableau de bord"
  },
  "الإشعارات": {
    "en": "Notifications",
    "fr": "Notifications"
  },
  "إشعار": {
    "en": "Notification",
    "fr": "Notification"
  },
  "لا توجد تفاصيل إضافية.": {
    "en": "No additional details.",
    "fr": "Aucun détail supplémentaire."
  },
  "المستخدمون النشطون": {
    "en": "Active Users",
    "fr": "Utilisateurs actifs"
  },
  "طلبات الصيانة المفتوحة": {
    "en": "Open Maintenance Requests",
    "fr": "Demandes de maintenance ouvertes"
  },
  "أوامر العمل النشطة": {
    "en": "Active Work Orders",
    "fr": "Ordres de travail actifs"
  },
  "أصناف منخفضة المخزون": {
    "en": "Low-stock Items",
    "fr": "Articles en stock faible"
  },
  "عقود تنتهي خلال 30 يوماً": {
    "en": "Contracts Expiring in 30 Days",
    "fr": "Contrats expirant dans 30 jours"
  },
  "إغلاق النموذج": {
    "en": "Close Form",
    "fr": "Fermer le formulaire"
  },
  "إضافة مستخدم": {
    "en": "Add User",
    "fr": "Ajouter un utilisateur"
  },
  "إضافة عقد": {
    "en": "Add Contract",
    "fr": "Ajouter un contrat"
  },
  "إضافة سجل": {
    "en": "Add Record",
    "fr": "Ajouter un enregistrement"
  },
  "تعديل السجل": {
    "en": "Edit Record",
    "fr": "Modifier l’enregistrement"
  },
  "مستخدم جديد": {
    "en": "New User",
    "fr": "Nouvel utilisateur"
  },
  "عقد جديد": {
    "en": "New Contract",
    "fr": "Nouveau contrat"
  },
  "سجل جديد": {
    "en": "New Record",
    "fr": "Nouvel enregistrement"
  },
  "اتركه فارغاً دون تغيير كلمة المرور": {
    "en": "Leave blank to keep the current password",
    "fr": "Laisser vide pour conserver le mot de passe actuel"
  },
  "جارٍ الحفظ...": {
    "en": "Saving…",
    "fr": "Enregistrement…"
  },
  "حفظ التعديلات": {
    "en": "Save Changes",
    "fr": "Enregistrer les modifications"
  },
  "حفظ": {
    "en": "Save",
    "fr": "Enregistrer"
  },
  "نعم": {
    "en": "Yes",
    "fr": "Oui"
  },
  "لا": {
    "en": "No",
    "fr": "Non"
  },
  "تعطيل": {
    "en": "Deactivate",
    "fr": "Désactiver"
  },
  "تفعيل": {
    "en": "Activate",
    "fr": "Activer"
  },
  "إعادة فتح": {
    "en": "Reopen",
    "fr": "Rouvrir"
  },
  "إغلاق العقد": {
    "en": "Close Contract",
    "fr": "Clôturer le contrat"
  },
  "مرحباً بعودتك": {
    "en": "Welcome Back",
    "fr": "Bon retour"
  },
  "منصة إدارة وتشغيل وصيانة المرافق": {
    "en": "Integrated Facility Management Platform",
    "fr": "Plateforme intégrée de gestion des installations"
  },
  "رمز المؤسسة": {
    "en": "Organization Code",
    "fr": "Code de l’organisation"
  },
  "كلمة المرور": {
    "en": "Password",
    "fr": "Mot de passe"
  },
  "يتم إنشاء المؤسسة والمدير الأول عبر إجراء التهيئة الأولية الآمن.": {
    "en": "The organization and first administrator are created through the secure initial setup process.",
    "fr": "L’organisation et son premier administrateur sont créés via la procédure sécurisée d’initialisation."
  },
  "▦　لوحة التحكم": {
    "en": "▦　Dashboard",
    "fr": "▦　Tableau de bord"
  },
  "تسجيل الخروج": {
    "en": "Sign out",
    "fr": "Déconnexion"
  },
  "مساحة العمل": {
    "en": "Workspace",
    "fr": "Espace de travail"
  },
  "صندوق الإشعارات": {
    "en": "Notification Inbox",
    "fr": "Boîte de notifications"
  },
  "تحديد الكل كمقروء": {
    "en": "Mark all as read",
    "fr": "Tout marquer comme lu"
  },
  "لا توجد إشعارات حالياً.": {
    "en": "No notifications right now.",
    "fr": "Aucune notification pour le moment."
  },
  "مقروء": {
    "en": "Read",
    "fr": "Lu"
  },
  "ملخص تشغيلي مباشر لبيانات مؤسستك.": {
    "en": "Live operational overview of your organization.",
    "fr": "Vue opérationnelle en direct de votre organisation."
  },
  "جارٍ تحميل المؤشرات التشغيلية...": {
    "en": "Loading operational metrics…",
    "fr": "Chargement des indicateurs opérationnels…"
  },
  "فتح الوحدة ←": {
    "en": "Open module →",
    "fr": "Ouvrir le module →"
  },
  "حالة الاتصال": {
    "en": "Connection Status",
    "fr": "État de la connexion"
  },
  "تم تسجيل الدخول بنجاح. يتم تحميل البيانات من واجهة BINA API مباشرة عند فتح كل وحدة.": {
    "en": "Signed in successfully. Data is loaded directly from the BINA API when each module is opened.",
    "fr": "Connexion réussie. Les données sont chargées directement depuis l’API BINA à l’ouverture de chaque module."
  },
  "الجلسة نشطة": {
    "en": "Session Active",
    "fr": "Session active"
  },
  "السجلات:": {
    "en": "Records:",
    "fr": "Enregistrements :"
  },
  "تحديث": {
    "en": "Refresh",
    "fr": "Actualiser"
  },
  "تصدير CSV": {
    "en": "Export CSV",
    "fr": "Exporter CSV"
  },
  "مدير نظام": {
    "en": "System Administrator",
    "fr": "Administrateur système"
  },
  "مدير": {
    "en": "Manager",
    "fr": "Gestionnaire"
  },
  "مهندس": {
    "en": "Engineer",
    "fr": "Ingénieur"
  },
  "فني": {
    "en": "Technician",
    "fr": "Technicien"
  },
  "موظف": {
    "en": "Staff",
    "fr": "Employé"
  },
  "مشاهد": {
    "en": "Viewer",
    "fr": "Lecteur"
  },
  "العربية": {
    "en": "العربية",
    "fr": "Arabe"
  },
  "الاسم الكامل": {
    "en": "Full Name",
    "fr": "Nom complet"
  },
  "رقم الهاتف": {
    "en": "Phone Number",
    "fr": "Téléphone"
  },
  "عنوان العقد": {
    "en": "Contract Title",
    "fr": "Titre du contrat"
  },
  "اسم المقاول": {
    "en": "Contractor Name",
    "fr": "Nom du prestataire"
  },
  "تاريخ البداية": {
    "en": "Start Date",
    "fr": "Date de début"
  },
  "تاريخ النهاية": {
    "en": "End Date",
    "fr": "Date de fin"
  },
  "قيمة العقد": {
    "en": "Contract Value",
    "fr": "Valeur du contrat"
  },
  "قيد الإجراء": {
    "en": "Pending",
    "fr": "En attente"
  },
  "منتهي": {
    "en": "Expired",
    "fr": "Expiré"
  },
  "مغلق": {
    "en": "Closed",
    "fr": "Clôturé"
  },
  "اسم المبنى": {
    "en": "Building Name",
    "fr": "Nom du bâtiment"
  },
  "عدد الطوابق": {
    "en": "Number of Floors",
    "fr": "Nombre d’étages"
  },
  "معرّف المبنى": {
    "en": "Building ID",
    "fr": "ID du bâtiment"
  },
  "معرّف الأصل": {
    "en": "Asset ID",
    "fr": "ID de l’équipement"
  },
  "اسم المساحة": {
    "en": "Space Name",
    "fr": "Nom de l’espace"
  },
  "اسم الأصل": {
    "en": "Asset Name",
    "fr": "Nom de l’équipement"
  },
  "معرّف المساحة": {
    "en": "Space ID",
    "fr": "ID de l’espace"
  },
  "الشركة المصنعة": {
    "en": "Manufacturer",
    "fr": "Fabricant"
  },
  "تشغيلي": {
    "en": "Operational",
    "fr": "Opérationnel"
  },
  "قيد الصيانة": {
    "en": "Under Maintenance",
    "fr": "En maintenance"
  },
  "خارج الخدمة": {
    "en": "Out of Service",
    "fr": "Hors service"
  },
  "منخفضة": {
    "en": "Low",
    "fr": "Faible"
  },
  "متوسطة": {
    "en": "Medium",
    "fr": "Moyenne"
  },
  "عالية": {
    "en": "High",
    "fr": "Élevée"
  },
  "حرجة": {
    "en": "Critical",
    "fr": "Critique"
  },
  "عنوان الطلب": {
    "en": "Request Title",
    "fr": "Titre de la demande"
  },
  "عادية": {
    "en": "Normal",
    "fr": "Normale"
  },
  "عاجلة": {
    "en": "Urgent",
    "fr": "Urgente"
  },
  "معرّف طلب الصيانة": {
    "en": "Maintenance Request ID",
    "fr": "ID de la demande de maintenance"
  },
  "معرّف الفني": {
    "en": "Technician ID",
    "fr": "ID du technicien"
  },
  "اسم الصنف": {
    "en": "Item Name",
    "fr": "Nom de l’article"
  },
  "معرّف صنف المخزون": {
    "en": "Inventory Item ID",
    "fr": "ID de l’article en stock"
  },
  "إلغاء": {
    "en": "Cancel",
    "fr": "Annuler"
  },
  "جارٍ تحميل البيانات...": {
    "en": "Loading data…",
    "fr": "Chargement des données…"
  },
  "لا توجد سجلات لعرضها حالياً.": {
    "en": "No records to display yet.",
    "fr": "Aucun enregistrement à afficher."
  },
  "إجراءات": {
    "en": "Actions",
    "fr": "Actions"
  },
  "تعديل": {
    "en": "Edit",
    "fr": "Modifier"
  },
  "حذف": {
    "en": "Delete",
    "fr": "Supprimer"
  },
  "المرفقات": {
    "en": "Attachments",
    "fr": "Pièces jointes"
  },
  "الملفات خاصة ومحفوظة داخل مساحة تخزين غير عامة.": {
    "en": "Files are private and stored in non-public storage.",
    "fr": "Les fichiers sont privés et stockés dans un espace non public."
  },
  "إغلاق": {
    "en": "Close",
    "fr": "Fermer"
  },
  "رفع ملف (PDF أو PNG أو JPG أو WEBP، حتى 10 MB)": {
    "en": "Upload file (PDF, PNG, JPG or WEBP, up to 10 MB)",
    "fr": "Téléverser un fichier (PDF, PNG, JPG ou WEBP, jusqu’à 10 Mo)"
  },
  "جارٍ تنفيذ العملية...": {
    "en": "Working…",
    "fr": "Opération en cours…"
  },
  "لا توجد مرفقات لهذا السجل.": {
    "en": "No attachments for this record.",
    "fr": "Aucune pièce jointe pour cet enregistrement."
  },
  "تنزيل": {
    "en": "Download",
    "fr": "Télécharger"
  },

  "مرحباً،": { "en": "Hello,", "fr": "Bonjour," },
  "مرفقات:": { "en": "Attachments:", "fr": "Pièces jointes :" },
  "تعذر تنفيذ الطلب": { "en": "Could not complete the request", "fr": "Impossible d’effectuer la demande" },
  "تعذر رفع الملف": { "en": "Could not upload file", "fr": "Impossible de téléverser le fichier" },
  "عنوان الموقع": { "en": "Address", "fr": "Adresse" },
  "بداية التنفيذ الفعلية": { "en": "Actual Start", "fr": "Début réel" },
  "نهاية التنفيذ الفعلية": { "en": "Actual End", "fr": "Fin réelle" }

};

const codeTranslations: Record<string, { ar: string; en: string; fr: string }> = {
  "active": {
    "ar": "نشط",
    "en": "Active",
    "fr": "Actif"
  },
  "pending": {
    "ar": "قيد الانتظار",
    "en": "Pending",
    "fr": "En attente"
  },
  "expired": {
    "ar": "منتهي",
    "en": "Expired",
    "fr": "Expiré"
  },
  "closed": {
    "ar": "مغلق",
    "en": "Closed",
    "fr": "Clôturé"
  },
  "operational": {
    "ar": "تشغيلي",
    "en": "Operational",
    "fr": "Opérationnel"
  },
  "under_maintenance": {
    "ar": "قيد الصيانة",
    "en": "Under Maintenance",
    "fr": "En maintenance"
  },
  "out_of_service": {
    "ar": "خارج الخدمة",
    "en": "Out of Service",
    "fr": "Hors service"
  },
  "low": {
    "ar": "منخفض",
    "en": "Low",
    "fr": "Faible"
  },
  "medium": {
    "ar": "متوسط",
    "en": "Medium",
    "fr": "Moyen"
  },
  "high": {
    "ar": "مرتفع",
    "en": "High",
    "fr": "Élevé"
  },
  "critical": {
    "ar": "حرج",
    "en": "Critical",
    "fr": "Critique"
  },
  "normal": {
    "ar": "عادي",
    "en": "Normal",
    "fr": "Normal"
  },
  "urgent": {
    "ar": "عاجل",
    "en": "Urgent",
    "fr": "Urgent"
  },
  "open": {
    "ar": "مفتوح",
    "en": "Open",
    "fr": "Ouvert"
  },
  "in_progress": {
    "ar": "قيد التنفيذ",
    "en": "In Progress",
    "fr": "En cours"
  },
  "completed": {
    "ar": "مكتمل",
    "en": "Completed",
    "fr": "Terminé"
  },
  "cancelled": {
    "ar": "ملغي",
    "en": "Cancelled",
    "fr": "Annulé"
  },
  "preventive": {
    "ar": "وقائي",
    "en": "Preventive",
    "fr": "Préventif"
  },
  "corrective": {
    "ar": "تصحيحي",
    "en": "Corrective",
    "fr": "Correctif"
  },
  "piece": {
    "ar": "قطعة",
    "en": "Piece",
    "fr": "Pièce"
  },
  "admin": {
    "ar": "مدير نظام",
    "en": "System Administrator",
    "fr": "Administrateur système"
  },
  "manager": {
    "ar": "مدير",
    "en": "Manager",
    "fr": "Gestionnaire"
  },
  "engineer": {
    "ar": "مهندس",
    "en": "Engineer",
    "fr": "Ingénieur"
  },
  "technician": {
    "ar": "فني",
    "en": "Technician",
    "fr": "Technicien"
  },
  "staff": {
    "ar": "موظف",
    "en": "Staff",
    "fr": "Employé"
  },
  "viewer": {
    "ar": "مشاهد",
    "en": "Viewer",
    "fr": "Lecteur"
  }
};

export function t(value: string, language: Language): string {
  const code = codeTranslations[value];
  if (code) return code[language];
  if (language === "ar") return value;
  const entry = translations[value];
  return entry?.[language] ?? value;
}
