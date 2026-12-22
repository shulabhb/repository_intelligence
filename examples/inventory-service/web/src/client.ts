export interface Item {
  sku: string;
  name: string;
  quantity: number;
}

export async function listItems(baseUrl: string): Promise<Item[]> {
  const response = await fetch(`${baseUrl}/items`);
  if (!response.ok) {
    throw new Error(`list failed: ${response.status}`);
  }
  return (await response.json()) as Item[];
}

export async function createItem(baseUrl: string, item: Item): Promise<Item> {
  const response = await fetch(`${baseUrl}/items`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(item),
  });
  if (!response.ok) {
    throw new Error(`create failed: ${response.status}`);
  }
  return (await response.json()) as Item;
}
