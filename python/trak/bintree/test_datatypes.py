import unittest

from list_types import list_primitive, sstack, qqueue


class TestListPrimitive(unittest.TestCase):
    def setUp(self):
        self.obj = list_primitive()

    def test_init_creates_empty_stack(self):
        self.assertEqual(self.obj.stack, [])

    def test_is_empty_true_on_new_object(self):
        self.assertTrue(self.obj.isEmpty())

    def test_is_empty_false_when_stack_has_items(self):
        self.obj.stack.append(1)
        self.assertFalse(self.obj.isEmpty())

    def test_is_empty_true_after_items_removed(self):
        self.obj.stack.append(1)
        self.obj.stack.pop()
        self.assertTrue(self.obj.isEmpty())

    def test_instances_do_not_share_stack(self):
        other = list_primitive()
        self.obj.stack.append(1)
        self.assertEqual(other.stack, [])


class TestSstack(unittest.TestCase):
    def setUp(self):
        self.s = sstack()

    def test_inherits_from_list_primitive(self):
        self.assertIsInstance(self.s, list_primitive)

    def test_new_stack_is_empty(self):
        self.assertTrue(self.s.isEmpty())

    def test_push_adds_item(self):
        self.s.push(1)
        self.assertFalse(self.s.isEmpty())
        self.assertEqual(self.s.stack, [1])

    def test_push_multiple_items_order(self):
        self.s.push(1)
        self.s.push(2)
        self.s.push(3)
        self.assertEqual(self.s.stack, [1, 2, 3])

    def test_pop_returns_last_pushed(self):
        self.s.push(1)
        self.s.push(2)
        self.assertEqual(self.s.pop(), 2)
        self.assertEqual(self.s.stack, [1])

    def test_pop_lifo_order(self):
        for i in (1, 2, 3):
            self.s.push(i)
        self.assertEqual([self.s.pop(), self.s.pop(), self.s.pop()], [3, 2, 1])
        self.assertTrue(self.s.isEmpty())

    def test_pop_on_empty_returns_zero(self):
        self.assertEqual(self.s.pop(), 0)

    def test_pop_on_empty_does_not_change_stack(self):
        self.s.pop()
        self.assertEqual(self.s.stack, [])

    def test_peek_returns_top_without_removing(self):
        self.s.push(1)
        self.s.push(2)
        self.assertEqual(self.s.peek(), 2)
        self.assertEqual(self.s.stack, [1, 2])

    def test_peek_on_empty_returns_zero(self):
        self.assertEqual(self.s.peek(), 0)

    def test_peek_after_pop(self):
        self.s.push(1)
        self.s.push(2)
        self.s.pop()
        self.assertEqual(self.s.peek(), 1)

    def test_push_different_types(self):
        self.s.push("a")
        self.s.push(None)
        self.s.push([1, 2])
        self.assertEqual(self.s.stack, ["a", None, [1, 2]])
        self.assertEqual(self.s.pop(), [1, 2])
        self.assertIsNone(self.s.pop())
        self.assertEqual(self.s.pop(), "a")

    def test_push_zero_then_pop_returns_zero_and_empties(self):
        self.s.push(0)
        self.assertFalse(self.s.isEmpty())
        self.assertEqual(self.s.pop(), 0)
        self.assertTrue(self.s.isEmpty())


class TestQqueue(unittest.TestCase):
    def setUp(self):
        self.q = qqueue()

    def test_inherits_from_sstack_and_list_primitive(self):
        self.assertIsInstance(self.q, sstack)
        self.assertIsInstance(self.q, list_primitive)

    def test_new_queue_is_empty(self):
        self.assertTrue(self.q.isEmpty())

    def test_push_inserts_at_front(self):
        self.q.push(1)
        self.q.push(2)
        self.q.push(3)
        self.assertEqual(self.q.stack, [3, 2, 1])

    def test_push_single_item(self):
        self.q.push(1)
        self.assertEqual(self.q.stack, [1])
        self.assertFalse(self.q.isEmpty())

    def test_peek_returns_first_element(self):
        self.q.push(1)
        self.q.push(2)
        self.assertEqual(self.q.peek(), 2)

    def test_peek_does_not_remove(self):
        self.q.push(1)
        self.q.peek()
        self.assertEqual(self.q.stack, [1])

    def test_peek_on_empty_returns_zero(self):
        self.assertEqual(self.q.peek(), 0)

    def test_pop_removes_first_element(self):
        self.q.push(1)
        self.q.push(2)
        self.q.pop()
        self.assertEqual(self.q.stack, [1])

    def test_pop_returns_none(self):
        self.q.push(1)
        self.assertIsNone(self.q.pop())

    def test_pop_until_empty(self):
        self.q.push(1)
        self.q.push(2)
        self.q.pop()
        self.q.pop()
        self.assertTrue(self.q.isEmpty())

    def test_pop_on_empty_raises_index_error(self):
        with self.assertRaises(IndexError):
            self.q.pop()

    def test_peek_after_pop(self):
        self.q.push(1)
        self.q.push(2)
        self.q.push(3)
        self.q.pop()
        self.assertEqual(self.q.peek(), 2)

    def test_peek_on_empty_after_pops(self):
        self.q.push(1)
        self.q.pop()
        self.assertEqual(self.q.peek(), 0)

    def test_push_different_types(self):
        self.q.push("a")
        self.q.push(None)
        self.assertEqual(self.q.stack, [None, "a"])
        self.assertIsNone(self.q.peek())


if __name__ == "__main__":
    unittest.main()
