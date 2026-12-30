import type { ThemeMode } from "../../../packages/contracts/src/index";
import { graphqlRequest } from "./api";

export interface PublicProductItem {
  id: string;
  name: string;
  genericName?: string | null;
  manufacturerName?: string | null;
  brandName?: string | null;
  categoryName?: string | null;
  packLabel?: string | null;
  hsnCode?: string | null;
  gstRate?: string | null;
  mrp?: string | null;
  drugSchedule?: string | null;
  requiresColdChain?: boolean;
}

export interface PublicCatalogueResult {
  nodes: PublicProductItem[];
  pageInfo: {
    hasNextPage: boolean;
    endCursor?: string | null;
  };
}

export interface TrackingStatusItem {
  status: string;
  stopStatus: string;
  updatedAt: string;
  estimatedAt?: string | null;
}

export type EnquiryType = "PARTNER" | "CONTACT" | "OTHER";

export interface PartnerEnquiryInput {
  enquiryType: EnquiryType;
  name: string;
  businessName?: string | null;
  email?: string | null;
  phone?: string | null;
  message: string;
}

export type LegalDocType = "TERMS" | "PRIVACY" | "REFUND_POLICY" | "FAQ";

export interface LegalDocumentItem {
  id: string;
  docType: LegalDocType;
  docVersion: string;
  title: string;
  content: string;
  effectiveFrom?: string | null;
  status: string;
  updatedAt: string;
}

export interface UserPreferencesItem {
  id: string;
  userId: string;
  theme: ThemeMode;
  settings: Record<string, unknown>;
  updatedAt: string;
  version: number;
}

const PUBLIC_CATALOGUE_QUERY = `
  query PublicCatalogue($search: String, $first: Int, $after: String) {
    publicCatalogue(search: $search, first: $first, after: $after) {
      nodes {
        id
        name
        genericName
        manufacturerName
        brandName
        categoryName
        packLabel
        hsnCode
        gstRate
        mrp
        drugSchedule
        requiresColdChain
      }
      pageInfo {
        hasNextPage
        endCursor
      }
    }
  }
`;

const TRACK_DELIVERY_PUBLIC_QUERY = `
  query TrackDeliveryPublic($token: String!) {
    trackDeliveryPublic(token: $token) {
      status
      stopStatus
      updatedAt
      estimatedAt
    }
  }
`;

const SUBMIT_PARTNER_ENQUIRY_MUTATION = `
  mutation SubmitPartnerEnquiry($input: PartnerEnquiryInput!) {
    submitPartnerEnquiry(input: $input)
  }
`;

const LEGAL_DOCUMENTS_QUERY = `
  query LegalDocuments($docType: LegalType) {
    legalDocuments(docType: $docType) {
      id
      docType
      docVersion
      title
      content
      effectiveFrom
      status
      updatedAt
    }
  }
`;

const UPDATE_MY_PREFERENCES_MUTATION = `
  mutation UpdateMyPreferences($theme: Theme, $settings: JSON) {
    updateMyPreferences(theme: $theme, settings: $settings) {
      id
      userId
      theme
      settings
      updatedAt
      version
    }
  }
`;

const CHANGE_MY_PASSWORD_MUTATION = `
  mutation ChangeMyPassword($currentPassword: String!, $newPassword: String!) {
    changeMyPassword(currentPassword: $currentPassword, newPassword: $newPassword)
  }
`;

export interface PublicTaxonomyData {
  categories: Array<{ id: string; name: string; slug: string }>;
  manufacturers: Array<{ id: string; name: string }>;
  brands: Array<{ id: string; name: string; manufacturerId: string }>;
}

function toSlug(value: string): string {
  return value
    .toLowerCase()
    .trim()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "");
}

export async function fetchPublicTaxonomy(): Promise<PublicTaxonomyData> {
  const { nodes } = await fetchPublicCatalogue(undefined, 100);
  const categoryMap = new Map<string, { id: string; name: string; slug: string }>();
  const manufacturerMap = new Map<string, { id: string; name: string }>();
  const brandMap = new Map<string, { id: string; name: string; manufacturerId: string }>();

  for (const item of nodes) {
    const catName = item.categoryName?.trim();
    if (catName) {
      const slug = toSlug(catName) || catName;
      if (!categoryMap.has(slug)) {
        categoryMap.set(slug, { id: slug, name: catName, slug });
      }
    }
    const mfgName = item.manufacturerName?.trim();
    const mfgId = mfgName ? toSlug(mfgName) || mfgName : "unassigned";
    if (mfgName && !manufacturerMap.has(mfgId)) {
      manufacturerMap.set(mfgId, { id: mfgId, name: mfgName });
    }
    const brandName = item.brandName?.trim();
    if (brandName) {
      const brandId = toSlug(brandName) || brandName;
      if (!brandMap.has(brandId)) {
        brandMap.set(brandId, { id: brandId, name: brandName, manufacturerId: mfgId });
      }
    }
  }

  return {
    categories: Array.from(categoryMap.values()).sort((a, b) => a.name.localeCompare(b.name)),
    manufacturers: Array.from(manufacturerMap.values()).sort((a, b) => a.name.localeCompare(b.name)),
    brands: Array.from(brandMap.values()).sort((a, b) => a.name.localeCompare(b.name)),
  };
}

export async function fetchPublicCatalogue(
  search?: string,
  first = 24,
  after?: string | null
): Promise<PublicCatalogueResult> {
  const data = await graphqlRequest<{ publicCatalogue: PublicCatalogueResult }>(
    PUBLIC_CATALOGUE_QUERY,
    { search: search?.trim() || null, first, after: after || null },
    { operationName: "PublicCatalogue" }
  );
  return data.publicCatalogue;
}

export async function trackDeliveryPublic(token: string): Promise<TrackingStatusItem> {
  const data = await graphqlRequest<{ trackDeliveryPublic: TrackingStatusItem }>(
    TRACK_DELIVERY_PUBLIC_QUERY,
    { token: token.trim() },
    { operationName: "TrackDeliveryPublic" }
  );
  return data.trackDeliveryPublic;
}

export async function submitPartnerEnquiry(input: PartnerEnquiryInput): Promise<boolean> {
  const data = await graphqlRequest<{ submitPartnerEnquiry: boolean }>(
    SUBMIT_PARTNER_ENQUIRY_MUTATION,
    { input },
    { operationName: "SubmitPartnerEnquiry" }
  );
  return data.submitPartnerEnquiry;
}

export async function fetchLegalDocuments(docType?: LegalDocType): Promise<LegalDocumentItem[]> {
  const data = await graphqlRequest<{ legalDocuments: LegalDocumentItem[] }>(
    LEGAL_DOCUMENTS_QUERY,
    { docType: docType ?? null },
    { operationName: "LegalDocuments" }
  );
  return data.legalDocuments;
}

export async function updateMyPreferences(
  theme: ThemeMode | null,
  settings: Record<string, unknown> | null,
  token: string
): Promise<UserPreferencesItem> {
  const data = await graphqlRequest<{ updateMyPreferences: UserPreferencesItem }>(
    UPDATE_MY_PREFERENCES_MUTATION,
    { theme, settings },
    { operationName: "UpdateMyPreferences", token }
  );
  return data.updateMyPreferences;
}

export async function changeMyPassword(
  currentPassword: string,
  newPassword: string,
  token: string
): Promise<boolean> {
  const data = await graphqlRequest<{ changeMyPassword: boolean }>(
    CHANGE_MY_PASSWORD_MUTATION,
    { currentPassword, newPassword },
    { operationName: "ChangeMyPassword", token }
  );
  return data.changeMyPassword;
}
