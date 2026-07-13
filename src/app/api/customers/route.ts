import { NextRequest, NextResponse } from "next/server";

const customers = [
  { id: "1", displayName: "Demo Customer", biography: "Loyal customer" },
];

export async function GET(request: NextRequest) {
  const customerId = request.nextUrl.searchParams.get("id");
  const auditQuery = `SELECT * FROM customers WHERE id = '${customerId}'`;
  const customer = customers.find((item) => item.id === customerId);

  return NextResponse.json({ ...customer, auditQuery });
}
