import { graphqlRequest } from "./api";

export interface NotificationItem {
  id: string;
  category: string;
  title: string;
  body: string;
  readAt?: string | null;
  createdAt: string;
}

export interface SupportTicketItem {
  id: string;
  ticketNumber: string;
  category: string;
  subject: string;
  status: string;
  priority: string;
  createdAt: string;
}

const NOTIFICATIONS_QUERY = `
  query NotificationsInbox($unreadOnly: Boolean, $first: Int) {
    notificationsInbox(unreadOnly: $unreadOnly, first: $first) {
      nodes {
        id
        category
        title
        body
        readAt
        createdAt
      }
    }
  }
`;

const MARK_READ_MUTATION = `
  mutation MarkNotificationsRead($ids: [ID!], $all: Boolean) {
    markNotificationsRead(ids: $ids, all: $all)
  }
`;

const TICKETS_QUERY = `
  query HelpAndSupportTickets($first: Int) {
    helpAndSupportTickets(first: $first) {
      nodes {
        id
        ticketNumber
        category
        subject
        status
        priority
        createdAt
      }
    }
  }
`;

const CREATE_TICKET_MUTATION = `
  mutation CreateSupportTicket($input: SupportTicketInput!, $idempotencyKey: String!) {
    createSupportTicket(input: $input, idempotencyKey: $idempotencyKey) {
      id
      ticketNumber
      status
    }
  }
`;

export async function fetchNotificationsInbox(
  unreadOnly: boolean,
  token: string
): Promise<NotificationItem[]> {
  const data = await graphqlRequest<{
    notificationsInbox: { nodes: NotificationItem[] };
  }>(NOTIFICATIONS_QUERY, { unreadOnly, first: 25 }, { operationName: "NotificationsInbox", token });
  return data.notificationsInbox.nodes;
}

export async function markNotificationsRead(
  options: { ids?: string[]; all?: boolean },
  token: string
): Promise<number> {
  const data = await graphqlRequest<{ markNotificationsRead: number }>(
    MARK_READ_MUTATION,
    options,
    { operationName: "MarkNotificationsRead", token }
  );
  return data.markNotificationsRead;
}

export async function fetchSupportTickets(token: string): Promise<SupportTicketItem[]> {
  const data = await graphqlRequest<{
    helpAndSupportTickets: { nodes: SupportTicketItem[] };
  }>(TICKETS_QUERY, { first: 25 }, { operationName: "HelpAndSupportTickets", token });
  return data.helpAndSupportTickets.nodes;
}

export async function createSupportTicket(
  input: {
    category: string;
    subject: string;
    body: string;
    priority: "LOW" | "NORMAL" | "HIGH" | "URGENT";
  },
  token: string
): Promise<{ id: string; ticketNumber: string; status: string }> {
  const idempotencyKey =
    typeof crypto !== "undefined" && crypto.randomUUID
      ? crypto.randomUUID()
      : `tkt-${Date.now()}`;
  const data = await graphqlRequest<{
    createSupportTicket: { id: string; ticketNumber: string; status: string };
  }>(
    CREATE_TICKET_MUTATION,
    { input, idempotencyKey },
    { operationName: "CreateSupportTicket", token }
  );
  return data.createSupportTicket;
}
