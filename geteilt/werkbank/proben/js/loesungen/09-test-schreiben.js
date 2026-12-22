import { test } from "node:test";
import assert from "node:assert/strict";
import { punkte } from "../src/punkte.js";

test("leer", () => assert.deepEqual(punkte([]), { schwarz: 0, weiss: 0 }));
test("gemischt", () => assert.deepEqual(punkte([["S", "W", "."], ["W", "W", "S"]]), { schwarz: 2, weiss: 3 }));
test("letzte Zeile zählt", () => assert.deepEqual(punkte([["."], ["S"]]), { schwarz: 1, weiss: 0 }));
test("andere Werte", () => assert.deepEqual(punkte([[".", "x", 0]]), { schwarz: 0, weiss: 0 }));
