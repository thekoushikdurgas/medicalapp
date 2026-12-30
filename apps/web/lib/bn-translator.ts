"use client";

/**
 * Client-side Bengali (bn) / English (en) translator + INR currency normalizer.
 * Stores original English text in WeakMaps so switching back to "en" restores
 * every node without React hydration mismatches.
 */

export const BN_DICT: Record<string, string> = {
  // Brand & Topbar
  "Pharmacy Fantasy": "ফার্মেসি ফ্যান্টাসি",
  "B2B Pharmaceutical Distribution": "B2B ফার্মাসিউটিক্যাল ডিস্ট্রিবিউশন",
  "West Bengal B2B Distribution": "পশ্চিমবঙ্গ B2B ডিস্ট্রিবিউশন",
  "Public Information Portal": "পাবলিক তথ্য পোর্টাল",
  "License-Gated B2B Wholesale · Form 20B / 21B & GSTIN Verified":
    "লাইসেন্স-ভিত্তিক B2B পাইকারি · ফর্ম 20B / 21B ও GSTIN যাচাইকৃত",
  "Trade PTR & batch stock protected until KYC login":
    "KYC লগইনের আগে ট্রেড PTR ও ব্যাচ স্টক সুরক্ষিত",
  "Browse Catalogue": "ক্যাটালগ দেখুন",
  "Browse Public Catalogue": "পাবলিক ক্যাটালগ দেখুন",
  "KYC Portal": "KYC পোর্টাল",
  "Menu": "মেনু",

  // Navigation
  "Home": "হোম",
  "Overview": "সংক্ষিপ্ত বিবরণ",
  "Platform Overview": "প্ল্যাটফর্ম সংক্ষিপ্ত বিবরণ",
  "Catalogue": "ক্যাটালগ",
  "Public Catalogue": "পাবলিক ক্যাটালগ",
  "Products": "পণ্যসমূহ",
  "Categories": "বিভাগসমূহ",
  "Therapeutic Categories": "থেরাপিউটিক বিভাগসমূহ",
  "Brands": "ব্র্যান্ডসমূহ",
  "Brands & Manufacturers": "ব্র্যান্ড ও প্রস্তুতকারক",
  "Manufacturers": "প্রস্তুতকারক",
  "Track": "ট্র্যাক",
  "Track Delivery": "ডেলিভারি ট্র্যাক করুন",
  "Partner": "পার্টনার",
  "Become a Partner": "পার্টনার হন",
  "All Pages": "সব পেজ",
  "All Portals & Pages": "সব পোর্টাল ও পেজ",
  "Pharmacies": "ফার্মেসি",
  "For Pharmacies": "ফার্মেসির জন্য",
  "For Pharmacies & Distributors": "ফার্মেসি ও পরিবেশকদের জন্য",
  "How It Works": "কীভাবে কাজ করে",
  "How Ordering Works": "কীভাবে অর্ডার করবেন",
  "Support": "সহায়তা",
  "Public Support": "পাবলিক সহায়তা",
  "Contact & Enquiry": "যোগাযোগ ও অনুসন্ধান",
  "About": "আমাদের সম্পর্কে",
  "Retailers": "খুচরা বিক্রেতা",
  "Distributors": "পরিবেশক",
  "Knowledge Center": "জ্ঞান কেন্দ্র",
  "FAQ": "প্রশ্নোত্তর",
  "Refund Policy": "রিফান্ড নীতি",
  "Cold-Chain": "কোল্ড-চেইন",
  "Privacy": "গোপনীয়তা",
  "Privacy Policy": "গোপনীয়তা নীতি",
  "Terms": "শর্তাবলী",
  "Terms & Conditions": "শর্তাবলী",
  "Shipping Policy": "শিপিং নীতি",

  // Auth & Actions
  "Sign In": "সাইন ইন",
  "Sign Out": "সাইন আউট",
  "Partner Login": "পার্টনার লগইন",
  "Register": "নিবন্ধন",
  "Register Pharmacy": "ফার্মেসি নিবন্ধন",
  "Register Chemist": "কেমিস্ট নিবন্ধন",
  "Chemist Registration": "কেমিস্ট নিবন্ধন",
  "Unlock Trade Rates": "ট্রেড রেট আনলক করুন",
  "Search": "খুঁজুন",
  "Clear": "মুছুন",
  "Reset": "রিসেট",
  "Filter": "ফিল্টার",
  "Apply": "প্রয়োগ করুন",
  "Save": "সংরক্ষণ",
  "Save Changes": "পরিবর্তন সংরক্ষণ করুন",
  "Cancel": "বাতিল",
  "Close": "বন্ধ করুন",
  "Submit": "জমা দিন",
  "Continue": "চালিয়ে যান",
  "Back": "পিছনে",
  "Next": "পরবর্তী",
  "Retry": "আবার চেষ্টা করুন",
  "Refresh": "রিফ্রেশ",
  "Export": "এক্সপোর্ট",
  "Download": "ডাউনলোড",
  "Print": "প্রিন্ট",
  "View": "দেখুন",
  "View Details": "বিস্তারিত দেখুন",
  "Edit": "সম্পাদনা",
  "Delete": "মুছুন",
  "Approve": "অনুমোদন করুন",
  "Reject": "প্রত্যাখ্যান করুন",
  "Load More": "আরও লোড করুন",
  "Grid": "গ্রিড",
  "List": "তালিকা",

  // Landing & Public Pages
  "Compliant medicine wholesale built for licensed retail chemists.":
    "লাইসেন্সপ্রাপ্ত খুচরা কেমিস্টদের জন্য নির্মিত কমপ্লায়েন্ট ওষুধ পাইকারি ব্যবস্থা।",
  "Role Entry": "ভূমিকা প্রবেশ",
  "Compliance": "কমপ্লায়েন্স",
  "Role Portals": "ভূমিকা পোর্টাল",
  "Auth & KYC": "অথ ও KYC",
  "Support & Legal": "সহায়তা ও আইনি",
  "Flows & QA": "ফ্লো ও QA",
  "Browse Catalog →": "ক্যাটালগ দেখুন →",
  "Catalog": "ক্যাটালগ",
  "Catalog & Masters": "ক্যাটালগ ও মাস্টার",
  "Catalog & Taxonomy": "ক্যাটালগ ও শ্রেণীবিন্যাস",
  "Confidential Trade Data Protected": "গোপনীয় ট্রেড ডেটা সুরক্ষিত",
  "Delivery SLA →": "ডেলিভারি SLA →",
  "Form 20 / 21 retail license KYC": "ফর্ম ২০ / ২১ খুচরা লাইসেন্স KYC",
  "Fulfilment": "পূরণ ও ডিসপ্যাচ",
  "Governance": "গভর্নেন্স",
  "HSN & GST e-invoice ready": "HSN ও GST ই-ইনভয়েস প্রস্তুত",
  "Last-Mile": "লাস্ট-মাইল",
  "License-gated B2B trade access": "লাইসেন্স-ভিত্তিক B2B ট্রেড অ্যাক্সেস",
  "No Matching Preview SKUs": "কোনো মিল পাওয়া যায়নি",
  "No Public SKUs Available": "কোনো পাবলিক SKU উপলব্ধ নেই",
  "OTP-verified doorstep delivery": "OTP-যাচাইকৃত ডোরস্টেপ ডেলিভারি",
  "PTR & Stock:": "PTR ও স্টক:",
  "Pending Approval": "অনুমোদনের অপেক্ষায়",
  "Pending Business-Owner Approval": "ব্যবসার মালিকের অনুমোদনের অপেক্ষায়",
  "Platform": "প্ল্যাটফর্ম",
  "Portals & Auth": "পোর্টাল ও অথ",
  "Public Directory": "পাবলিক ডিরেক্টরি",
  "Public Discovery": "পাবলিক অনুসন্ধান",
  "Public MRP": "পাবলিক MRP",
  "Public Portal Directory": "পাবলিক পোর্টাল ডিরেক্টরি",
  "Public Resources": "পাবলিক রিসোর্স",
  "Ready to Onboard": "অনবোর্ডিংয়ের জন্য প্রস্তুত",
  "Register Now →": "এখনই নিবন্ধন করুন →",
  "Retail Chemists": "খুচরা কেমিস্ট",
  "Role Access": "ভূমিকা অ্যাক্সেস",
  "Select Portal →": "পোর্টাল নির্বাচন করুন →",
  "Solutions & Company": "সমাধান ও কোম্পানি",
  "Supply Network": "সরবরাহ নেটওয়ার্ক",
  "Support, Legal & QA": "সহায়তা, আইনি ও QA",
  "Unable to Load Catalogue Preview": "ক্যাটালগ প্রিভিউ লোড করা যায়নি",
  "Validated Hubs": "যাচাইকৃত হাব",
  "Verified Ordering": "যাচাইকৃত অর্ডারিং",
  "Workspace": "ওয়ার্কস্পেস",
  "Ambient & 2–8°C cold-chain handling": "সাধারণ ও ২–৮°C কোল্ড-চেইন হ্যান্ডলিং",
  "6 Role Workspaces": "৬টি ভূমিকা ওয়ার্কস্পেস",
  "25+ Public Pages": "২৫+ পাবলিক পেজ",
  "24 hr Review": "২৪ ঘণ্টায় পর্যালোচনা",
  "23 Routes": "২৩টি রুট",
  "20B / 21B & GSTIN": "20B / 21B ও GSTIN",
  "2–8°C & FEFO": "২–৮°C ও FEFO",
  "© 2026 Pharmacy Fantasy • Public Information Portal":
    "© ২০২৬ ফার্মেসি ফ্যান্টাসি • পাবলিক তথ্য পোর্টাল",
  "Pharmaceutical Product Categories": "ফার্মাসিউটিক্যাল পণ্যের বিভাগসমূহ",
  "View All Public SKUs": "সকল পাবলিক SKU দেখুন",
  "Storage Tiers": "স্টোরেজ স্তর",
  "Unlock PTR": "PTR আনলক করুন",
  "Search Categories": "বিভাগ খুঁজুন",
  "Storage & Handling": "স্টোরেজ ও হ্যান্ডলিং",
  "All Handling Types": "সকল হ্যান্ডলিং ধরন",
  "Unable to Load Categories": "বিভাগসমূহ লোড করা যায়নি",
  "Ambient Zone": "সাধারণ তাপমাত্রা জোন",
  "Ambient Zone (15°C–25°C)": "সাধারণ তাপমাত্রা জোন (১৫°C–২৫°C)",
  "Cold-Chain Zone": "কোল্ড-চেইন জোন",
  "Cold-Chain Zone (2°C–8°C)": "কোল্ড-চেইন জোন (২°C–৮°C)",
  "Need wholesale PTR & live batch availability?":
    "পাইকারি PTR ও লাইভ ব্যাচ প্রাপ্যতা প্রয়োজন?",
  "Public Pharmaceutical Catalogue": "পাবলিক ফার্মাসিউটিক্যাল ক্যাটালগ",
  "Permitted public SKU directory showing molecule, dosage form, pack size, and manufacturer. Trade rates and batch stock unlock after pharmacy KYC login.":
    "অণু, ডোজ ফর্ম, প্যাক সাইজ এবং প্রস্তুতকারক সহ অনুমোদিত পাবলিক SKU ডিরেক্টরি। ফার্মেসি KYC লগইনের পর ট্রেড রেট এবং ব্যাচ স্টক আনলক হয়।",
  "All SKUs": "সকল SKU",
  "Tablets & Capsules": "ট্যাবলেট ও ক্যাপসুল",
  "Chronic & Specialty": "ক্রনিক ও স্পেশালিটি",
  "Syrups": "সিরাপ",
  "All Categories": "সকল বিভাগ",
  "All Brands": "সকল ব্র্যান্ড",
  "All Storage": "সকল স্টোরেজ",
  "Ambient": "সাধারণ তাপমাত্রা",
  "2–8°C Cold-Chain": "২–৮°C কোল্ড-চেইন",
  "OTC": "ওটিসি (OTC)",
  "Unable to Load Catalogue": "ক্যাটালগ লোড করা যায়নি",
  "No matching SKUs found": "কোনো মিল পাওয়া যায়নি",
  "Molecule": "অণু (Molecule)",
  "Dosage Form": "ডোজ ফর্ম",
  "Pack Size": "প্যাক সাইজ",
  "Manufacturer": "প্রস্তুতকারক",
  "Brand": "ব্র্যান্ড",
  "Category": "বিভাগ",
  "Schedule": "শিডিউল",
  "Printed MRP": "মুদ্রিত MRP",
  "Trade PTR": "ট্রেড PTR",
  "KYC Required": "KYC প্রয়োজন",
  "Login for Trade Rate": "ট্রেড রেটের জন্য লগইন করুন",

  // Landing Hero & Tabs
  "West Bengal B2B Pharma Distribution": "পশ্চিমবঙ্গ B2B ফার্মা ডিস্ট্রিবিউশন",
  "Role Architecture & Workflow": "ভূমিকা কাঠামো ও কর্মপ্রবাহ",
  "4-Stage Order-to-POD": "৪-ধাপের অর্ডার-থেকে-POD",
  "Compliance & FEFO": "কমপ্লায়েন্স ও FEFO",
  "Portals": "পোর্টাল",
  "Auth & Onboarding": "অথ ও অনবোর্ডিং",
  "Shared & Support": "শেয়ার্ড ও সহায়তা",
  "QA & System": "QA ও সিস্টেম",

  // Login / Register / Auth
  "Back to Portal": "পোর্টালে ফিরে যান",
  "Sign in to Pharmacy Fantasy": "ফার্মেসি ফ্যান্টাসিতে সাইন ইন করুন",
  "Password Sign-In": "পাসওয়ার্ড সাইন-ইন",
  "Mobile OTP": "মোবাইল OTP",
  "Email OTP": "ইমেইল OTP",
  "Email or mobile number *": "ইমেইল বা মোবাইল নম্বর *",
  "Forgot password?": "পাসওয়ার্ড ভুলে গেছেন?",
  "Keep me signed in on this device": "এই ডিভাইসে সাইন ইন থাকুন",
  "KYC Status": "KYC অবস্থা",
  "New chemist or delivery partner? Register here":
    "নতুন কেমিস্ট বা ডেলিভারি পার্টনার? এখানে নিবন্ধন করুন",
  "Welcome Back": "স্বাগতম",
  "Sign in to your Pharmacy Fantasy workspace": "আপনার ফার্মেসি ফ্যান্টাসি ওয়ার্কস্পেসে সাইন ইন করুন",
  "Email or Phone": "ইমেইল বা ফোন নম্বর",
  "Password": "পাসওয়ার্ড",
  "Forgot Password?": "পাসওয়ার্ড ভুলে গেছেন?",
  "Remember this device": "এই ডিভাইসটি মনে রাখুন",
  "Verify OTP": "OTP যাচাই করুন",
  "Resend OTP": "পুনরায় OTP পাঠান",
  "Reset Password": "পাসওয়ার্ড রিসেট করুন",
  "Access Denied": "অ্যাক্সেস অনুমোদিত নয়",
  "Verification Status": "যাচাইকরণের অবস্থা",

  // Track & Support & Partner
  "Track Your Delivery": "আপনার ডেলিভারি ট্র্যাক করুন",
  "Order / Challan / Tracking Code": "অর্ডার / চালান / ট্র্যাকিং কোড",
  "Track Order": "অর্ডার ট্র্যাক করুন",
  "Partner Enquiry": "পার্টনার অনুসন্ধান",
  "Submit Enquiry": "অনুসন্ধান জমা দিন",
  "Contact Support": "সহায়তায় যোগাযোগ করুন",
  "Frequently Asked Questions": "সচরাচর জিজ্ঞাসিত প্রশ্ন",
  "Pharmaceutical Knowledge Center": "ফার্মাসিউটিক্যাল জ্ঞান কেন্দ্র",

  // Role Portals & Common Tables
  "Dashboard": "ড্যাশবোর্ড",
  "Super Admin": "সুপার অ্যাডমিন",
  "Operations Admin": "অপারেশনস অ্যাডমিন",
  "Warehouse": "ওয়্যারহাউস",
  "Warehouse Operator": "ওয়্যারহাউস অপারেটর",
  "Shopkeeper": "দোকানদার",
  "Chemist": "কেমিস্ট",
  "Delivery": "ডেলিভারি",
  "Delivery Rider": "ডেলিভারি রাইডার",
  "Orders": "অর্ডারসমূহ",
  "Order Management": "অর্ডার ব্যবস্থাপনা",
  "Inventory": "ইনভেন্টরি",
  "Batches": "ব্যাচসমূহ",
  "Batches & FEFO": "ব্যাচ ও FEFO",
  "Procurement": "ক্রয় ও সংগ্রহ",
  "Suppliers": "সরবরাহকারী",
  "Invoices": "চালান (ইনভয়েস)",
  "GST Invoices": "GST ইনভয়েস",
  "Payments": "পেমেন্টসমূহ",
  "Reconciliation": "সমন্বয় (রিকনসিলিয়েশন)",
  "Returns": "রিটার্ন",
  "Credit Notes": "ক্রেডিট নোট",
  "Credit Limits": "ক্রেডিট সীমা",
  "Ledger": "লেজার",
  "Audit Logs": "অডিট লগ",
  "Roles & Permissions": "ভূমিকা ও অনুমতি",
  "Staff Directory": "কর্মী ডিরেক্টরি",
  "System Health": "সিস্টেম স্বাস্থ্য",
  "System Settings": "সিস্টেম সেটিংস",
  "Settings": "সেটিংস",
  "Notifications": "বিজ্ঞপ্তি",
  "Reports": "রিপোর্টসমূহ",
  "Cart": "কার্ট",
  "Team": "দল",
  "Handover": "হ্যান্ডওভার",
  "Trip": "ট্রিপ",
  "Proof of Delivery": "ডেলিভারির প্রমাণ (POD)",

  // Statuses & Placeholders
  "Loading...": "লোড হচ্ছে...",
  "Active": "সক্রিয়",
  "Inactive": "নিষ্ক্রিয়",
  "Pending": "মুলতুবি",
  "Verified": "যাচাইকৃত",
  "Approved": "অনুমোদিত",
  "Rejected": "প্রত্যাখ্যাত",
  "Delivered": "ডেলিভারি সম্পন্ন",
  "Dispatched": "পাঠানো হয়েছে",
  "Cancelled": "বাতিল",
  "Draft": "খসড়া",
  "Paid": "পরিশোধিত",
  "Overdue": "বকেয়া",
  "Status": "অবস্থা",
  "Actions": "কার্যক্রম",
  "Date": "তারিখ",
  "Amount": "পরিমাণ",
  "Total": "মোট",
  "Subtotal": "উপ-মোট",
  "GST": "GST",
  "Quantity": "পরিমাণ",
  "Search molecule, SKU, or manufacturer...": "অণু, SKU বা প্রস্তুতকারক খুঁজুন...",
  "Search Product or Molecule": "পণ্য বা অণু খুঁজুন",
  "Filter by category": "বিভাগ অনুযায়ী ফিল্টার",
  "Filter by brand": "ব্র্যান্ড অনুযায়ী ফিল্টার",
  "Search onboarding touchpoints or licence rules...": "অনবোর্ডিং টাচপয়েন্ট বা লাইসেন্স নিয়ম খুঁজুন...",
};

const BN_DIGITS = ["০", "১", "২", "৩", "৪", "৫", "৬", "৭", "৮", "৯"];

function toBengaliDigits(text: string): string {
  return text.replace(/[0-9]/g, (d) => BN_DIGITS[Number(d)]);
}

function translatePattern(text: string): string | null {
  const exact = BN_DICT[text];
  if (exact) return toBengaliDigits(exact);

  // "Showing X of Y SKUs"
  let m = text.match(/^Showing\s+(\d+)\s+of\s+(\d+)\s+SKUs$/i);
  if (m) return toBengaliDigits(`${m[2]}টি SKU-এর মধ্যে ${m[1]}টি প্রদর্শিত`);

  // "X SKUs"
  m = text.match(/^(\d+)\s+SKUs$/i);
  if (m) return toBengaliDigits(`${m[1]}টি SKU`);

  // "Public MRP · ₹ 234.90" or "MRP ₹ 234.90"
  m = text.match(/^Public MRP\s*·\s*(.+)$/i);
  if (m) return toBengaliDigits(`পাবলিক MRP · ${m[1]}`);

  // "Schedule H / H1 / G / X"
  m = text.match(/^Schedule\s+([A-Z0-9]+)$/i);
  if (m) return `শিডিউল ${m[1]}`;

  return null;
}

function normalizeCurrency(text: string): string {
  return text
    .replace(/৳\s*/g, "₹ ")
    .replace(/\bBDT\b/g, "INR")
    .replace(/টাকা/g, "রুপি");
}

const origTextMap = new WeakMap<Text, string>();
const origAttrMap = new WeakMap<Element, Record<string, string>>();
const ATTRS = ["placeholder", "title", "aria-label"] as const;

let observer: MutationObserver | null = null;
let isApplying = false;

function shouldSkipElement(el: Element | null): boolean {
  if (!el) return true;
  if (el.closest("script, style, noscript, code, pre, svg, .pf-font-mono, [data-no-translate]")) {
    return true;
  }
  return false;
}

function processRoot(root: Node, lang: "en" | "bn") {
  if (isApplying) return;
  isApplying = true;
  try {
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    let node: Node | null;
    while ((node = walker.nextNode())) {
      const t = node as Text;
      if (shouldSkipElement(t.parentElement)) continue;
      const raw = t.nodeValue ?? "";
      const trimmed = raw.trim();
      if (!trimmed) continue;

      if (lang === "bn") {
        // Never overwrite origTextMap if the node already contains Bengali (e.g. React-translated)
        if (/[\u0980-\u09FF]/.test(trimmed)) continue;
        if (!origTextMap.has(t)) {
          origTextMap.set(t, raw);
        }
        const orig = origTextMap.get(t) ?? raw;
        const origTrim = orig.trim();
        const translated = translatePattern(origTrim);
        const normalized = toBengaliDigits(normalizeCurrency(translated ?? origTrim));
        if (normalized !== trimmed) {
          const lead = orig.slice(0, orig.indexOf(origTrim));
          const trail = orig.slice(orig.indexOf(origTrim) + origTrim.length);
          t.nodeValue = `${lead}${normalized}${trail}`;
        }
      } else {
        const orig = origTextMap.get(t);
        if (orig !== undefined && t.nodeValue !== orig) {
          t.nodeValue = normalizeCurrency(orig);
        } else if (/[৳]|BDT|টাকা/.test(raw)) {
          t.nodeValue = normalizeCurrency(raw);
        }
      }
    }

    if (root instanceof Element || root instanceof Document) {
      const scope = root instanceof Document ? root.body : root;
      if (scope) {
        const elements = scope.querySelectorAll("[placeholder], [title], [aria-label]");
        elements.forEach((el) => {
          if (shouldSkipElement(el)) return;
          let saved = origAttrMap.get(el);
          if (!saved) {
            saved = {};
            for (const attr of ATTRS) {
              const v = el.getAttribute(attr);
              if (v !== null) saved[attr] = v;
            }
            origAttrMap.set(el, saved);
          }
          for (const attr of ATTRS) {
            const origVal = saved[attr];
            if (origVal === undefined) continue;
            if (lang === "bn") {
              const tr = translatePattern(origVal.trim());
              const nextVal = normalizeCurrency(tr ?? origVal);
              if (el.getAttribute(attr) !== nextVal) {
                el.setAttribute(attr, nextVal);
              }
            } else if (el.getAttribute(attr) !== origVal) {
              el.setAttribute(attr, normalizeCurrency(origVal));
            }
          }
        });
      }
    }
  } finally {
    isApplying = false;
  }
}

export function syncLanguageDOM(lang: "en" | "bn"): () => void {
  if (typeof document === "undefined") return () => {};

  processRoot(document.body, lang);

  if (observer) {
    observer.disconnect();
    observer = null;
  }

  if (lang === "bn") {
    let rafId = 0;
    observer = new MutationObserver(() => {
      if (isApplying || rafId) return;
      rafId = window.requestAnimationFrame(() => {
        rafId = 0;
        processRoot(document.body, "bn");
      });
    });
    observer.observe(document.body, {
      childList: true,
      subtree: true,
      characterData: true,
    });
  }

  return () => {
    if (observer) {
      observer.disconnect();
      observer = null;
    }
  };
}
