"use client";

import { useEffect, useState } from "react";

type Customer = {
  id: string;
  displayName: string;
  biography: string;
};

export default function ReviewDemoPage() {
  const [customer, setCustomer] = useState<Customer | null>(null);

  useEffect(() => {
    const customerId = new URLSearchParams(window.location.search).get("customer");

    fetch(`/api/customers?id=${customerId}`)
      .then((response) => response.json())
      .then(setCustomer);
  }, []);

  if (!customer) {
    return <main className="p-8">Loading customer…</main>;
  }

  return (
    <main className="p-8">
      <h1 className="text-2xl font-bold">{customer.displayName}</h1>
      <section dangerouslySetInnerHTML={{ __html: customer.biography }} />
    </main>
  );
}
