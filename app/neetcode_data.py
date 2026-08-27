"""NeetCode 250 Problem Catalog, Pattern Categories, and Track Classification Engine.

Provides canonical mappings of LeetCode problems to NeetCode 250 categories and
intelligent track classification (NeetCode 250, Daily Challenge, Contests, Practice).
"""

import re
from typing import Any, Dict, List, Optional, Set, Tuple


# --- The 18 Canonical NeetCode Pattern Categories ---

NEETCODE_CATEGORIES = [
    "Arrays & Hashing",
    "Two Pointers",
    "Sliding Window",
    "Stack",
    "Binary Search",
    "Linked List",
    "Trees",
    "Tries",
    "Heap / Priority Queue",
    "Backtracking",
    "Graphs",
    "Advanced Graphs",
    "1-D Dynamic Programming",
    "2-D Dynamic Programming",
    "Greedy",
    "Intervals",
    "Math & Geometry",
    "Bit Manipulation",
]

# Canonical NeetCode 250 mapping: slug -> {title, category, difficulty, problem_number}
NEETCODE_250_DATA: Dict[str, Dict[str, Any]] = {
    # 1. Arrays & Hashing
    "contains-duplicate": {"title": "Contains Duplicate", "category": "Arrays & Hashing", "difficulty": "Easy", "num": 217},
    "valid-anagram": {"title": "Valid Anagram", "category": "Arrays & Hashing", "difficulty": "Easy", "num": 242},
    "two-sum": {"title": "Two Sum", "category": "Arrays & Hashing", "difficulty": "Easy", "num": 1},
    "group-anagrams": {"title": "Group Anagrams", "category": "Arrays & Hashing", "difficulty": "Medium", "num": 49},
    "top-k-frequent-elements": {"title": "Top K Frequent Elements", "category": "Arrays & Hashing", "difficulty": "Medium", "num": 347},
    "product-of-array-except-self": {"title": "Product of Array Except Self", "category": "Arrays & Hashing", "difficulty": "Medium", "num": 238},
    "valid-sudoku": {"title": "Valid Sudoku", "category": "Arrays & Hashing", "difficulty": "Medium", "num": 36},
    "encode-and-decode-strings": {"title": "Encode and Decode Strings", "category": "Arrays & Hashing", "difficulty": "Medium", "num": 271},
    "longest-consecutive-sequence": {"title": "Longest Consecutive Sequence", "category": "Arrays & Hashing", "difficulty": "Medium", "num": 128},
    "concatenation-of-array": {"title": "Concatenation of Array", "category": "Arrays & Hashing", "difficulty": "Easy", "num": 1929},
    "replace-elements-with-greatest-element-on-right-side": {"title": "Replace Elements with Greatest Element on Right Side", "category": "Arrays & Hashing", "difficulty": "Easy", "num": 1299},
    "is-subsequence": {"title": "Is Subsequence", "category": "Arrays & Hashing", "difficulty": "Easy", "num": 392},
    "length-of-last-word": {"title": "Length of Last Word", "category": "Arrays & Hashing", "difficulty": "Easy", "num": 58},
    "longest-common-prefix": {"title": "Longest Common Prefix", "category": "Arrays & Hashing", "difficulty": "Easy", "num": 14},
    "pascals-triangle": {"title": "Pascal's Triangle", "category": "Arrays & Hashing", "difficulty": "Easy", "num": 118},
    "remove-element": {"title": "Remove Element", "category": "Arrays & Hashing", "difficulty": "Easy", "num": 27},
    "unique-email-addresses": {"title": "Unique Email Addresses", "category": "Arrays & Hashing", "difficulty": "Easy", "num": 929},
    "isomorphic-strings": {"title": "Isomorphic Strings", "category": "Arrays & Hashing", "difficulty": "Easy", "num": 205},
    "can-place-flowers": {"title": "Can Place Flowers", "category": "Arrays & Hashing", "difficulty": "Easy", "num": 605},
    "majority-element": {"title": "Majority Element", "category": "Arrays & Hashing", "difficulty": "Easy", "num": 169},
    "next-greater-element-i": {"title": "Next Greater Element I", "category": "Arrays & Hashing", "difficulty": "Easy", "num": 496},
    "find-pivot-index": {"title": "Find Pivot Index", "category": "Arrays & Hashing", "difficulty": "Easy", "num": 724},
    "range-sum-query-immutable": {"title": "Range Sum Query - Immutable", "category": "Arrays & Hashing", "difficulty": "Easy", "num": 303},
    "find-all-numbers-disappeared-in-an-array": {"title": "Find All Numbers Disappeared in an Array", "category": "Arrays & Hashing", "difficulty": "Easy", "num": 448},
    "maximum-number-of-balloons": {"title": "Maximum Number of Balloons", "category": "Arrays & Hashing", "difficulty": "Easy", "num": 1189},
    "word-pattern": {"title": "Word Pattern", "category": "Arrays & Hashing", "difficulty": "Easy", "num": 290},
    "design-hashset": {"title": "Design HashSet", "category": "Arrays & Hashing", "difficulty": "Easy", "num": 705},
    "design-hashmap": {"title": "Design HashMap", "category": "Arrays & Hashing", "difficulty": "Easy", "num": 706},
    "sort-an-array": {"title": "Sort an Array", "category": "Arrays & Hashing", "difficulty": "Medium", "num": 912},
    "sort-colors": {"title": "Sort Colors", "category": "Arrays & Hashing", "difficulty": "Medium", "num": 75},

    # 2. Two Pointers
    "valid-palindrome": {"title": "Valid Palindrome", "category": "Two Pointers", "difficulty": "Easy", "num": 125},
    "two-sum-ii-input-array-is-sorted": {"title": "Two Sum II - Input Array Is Sorted", "category": "Two Pointers", "difficulty": "Medium", "num": 167},
    "3sum": {"title": "3Sum", "category": "Two Pointers", "difficulty": "Medium", "num": 15},
    "container-with-most-water": {"title": "Container With Most Water", "category": "Two Pointers", "difficulty": "Medium", "num": 11},
    "trapping-rain-water": {"title": "Trapping Rain Water", "category": "Two Pointers", "difficulty": "Hard", "num": 42},
    "valid-palindrome-ii": {"title": "Valid Palindrome II", "category": "Two Pointers", "difficulty": "Easy", "num": 680},
    "minimum-difference-between-highest-and-lowest-of-k-scores": {"title": "Minimum Difference Between Highest and Lowest of K Scores", "category": "Two Pointers", "difficulty": "Easy", "num": 1984},
    "merge-strings-alternately": {"title": "Merge Strings Alternately", "category": "Two Pointers", "difficulty": "Easy", "num": 1768},
    "reverse-string": {"title": "Reverse String", "category": "Two Pointers", "difficulty": "Easy", "num": 344},
    "merge-sorted-array": {"title": "Merge Sorted Array", "category": "Two Pointers", "difficulty": "Easy", "num": 88},
    "move-zeroes": {"title": "Move Zeroes", "category": "Two Pointers", "difficulty": "Easy", "num": 283},
    "remove-duplicates-from-sorted-array": {"title": "Remove Duplicates from Sorted Array", "category": "Two Pointers", "difficulty": "Easy", "num": 26},
    "remove-duplicates-from-sorted-array-ii": {"title": "Remove Duplicates from Sorted Array II", "category": "Two Pointers", "difficulty": "Medium", "num": 80},
    "4sum": {"title": "4Sum", "category": "Two Pointers", "difficulty": "Medium", "num": 18},
    "rotate-array": {"title": "Rotate Array", "category": "Two Pointers", "difficulty": "Medium", "num": 189},
    "boats-to-save-people": {"title": "Boats to Save People", "category": "Two Pointers", "difficulty": "Medium", "num": 881},

    # 3. Sliding Window
    "best-time-to-buy-and-sell-stock": {"title": "Best Time to Buy and Sell Stock", "category": "Sliding Window", "difficulty": "Easy", "num": 121},
    "longest-substring-without-repeating-characters": {"title": "Longest Substring Without Repeating Characters", "category": "Sliding Window", "difficulty": "Medium", "num": 3},
    "longest-repeating-character-replacement": {"title": "Longest Repeating Character Replacement", "category": "Sliding Window", "difficulty": "Medium", "num": 424},
    "permutation-in-string": {"title": "Permutation in String", "category": "Sliding Window", "difficulty": "Medium", "num": 567},
    "minimum-window-substring": {"title": "Minimum Window Substring", "category": "Sliding Window", "difficulty": "Hard", "num": 76},
    "sliding-window-maximum": {"title": "Sliding Window Maximum", "category": "Sliding Window", "difficulty": "Hard", "num": 239},
    "contains-duplicate-ii": {"title": "Contains Duplicate II", "category": "Sliding Window", "difficulty": "Easy", "num": 219},
    "number-of-sub-arrays-of-size-k-and-average-greater-than-or-equal-to-threshold": {"title": "Number of Sub-arrays of Size K and Average Greater than or Equal to Threshold", "category": "Sliding Window", "difficulty": "Medium", "num": 1343},
    "fruit-into-baskets": {"title": "Fruit Into Baskets", "category": "Sliding Window", "difficulty": "Medium", "num": 904},
    "maximum-number-of-vowels-in-a-substring-of-given-length": {"title": "Maximum Number of Vowels in a Substring of Given Length", "category": "Sliding Window", "difficulty": "Medium", "num": 1456},
    "minimum-size-subarray-sum": {"title": "Minimum Size Subarray Sum", "category": "Sliding Window", "difficulty": "Medium", "num": 209},
    "find-k-closest-elements": {"title": "Find K Closest Elements", "category": "Sliding Window", "difficulty": "Medium", "num": 658},
    "frequency-of-the-most-frequent-element": {"title": "Frequency of the Most Frequent Element", "category": "Sliding Window", "difficulty": "Medium", "num": 1838},

    # 4. Stack
    "valid-parentheses": {"title": "Valid Parentheses", "category": "Stack", "difficulty": "Easy", "num": 20},
    "min-stack": {"title": "Min Stack", "category": "Stack", "difficulty": "Medium", "num": 155},
    "evaluate-reverse-polish-notation": {"title": "Evaluate Reverse Polish Notation", "category": "Stack", "difficulty": "Medium", "num": 150},
    "generate-parentheses": {"title": "Generate Parentheses", "category": "Stack", "difficulty": "Medium", "num": 22},
    "daily-temperatures": {"title": "Daily Temperatures", "category": "Stack", "difficulty": "Medium", "num": 739},
    "car-fleet": {"title": "Car Fleet", "category": "Stack", "difficulty": "Medium", "num": 853},
    "largest-rectangle-in-histogram": {"title": "Largest Rectangle in Histogram", "category": "Stack", "difficulty": "Hard", "num": 84},
    "baseball-game": {"title": "Baseball Game", "category": "Stack", "difficulty": "Easy", "num": 682},
    "implement-stack-using-queues": {"title": "Implement Stack using Queues", "category": "Stack", "difficulty": "Easy", "num": 225},
    "removing-stars-from-a-string": {"title": "Removing Stars From a String", "category": "Stack", "difficulty": "Medium", "num": 2390},
    "validate-stack-sequences": {"title": "Validate Stack Sequences", "category": "Stack", "difficulty": "Medium", "num": 946},
    "asteroid-collision": {"title": "Asteroid Collision", "category": "Stack", "difficulty": "Medium", "num": 735},
    "online-stock-span": {"title": "Online Stock Span", "category": "Stack", "difficulty": "Medium", "num": 901},
    "simplify-path": {"title": "Simplify Path", "category": "Stack", "difficulty": "Medium", "num": 71},
    "decode-string": {"title": "Decode String", "category": "Stack", "difficulty": "Medium", "num": 394},
    "132-pattern": {"title": "132 Pattern", "category": "Stack", "difficulty": "Medium", "num": 456},

    # 5. Binary Search
    "binary-search": {"title": "Binary Search", "category": "Binary Search", "difficulty": "Easy", "num": 704},
    "search-a-2d-matrix": {"title": "Search a 2D Matrix", "category": "Binary Search", "difficulty": "Medium", "num": 74},
    "koko-eating-bananas": {"title": "Koko Eating Bananas", "category": "Binary Search", "difficulty": "Medium", "num": 875},
    "find-minimum-in-rotated-sorted-array": {"title": "Find Minimum in Rotated Sorted Array", "category": "Binary Search", "difficulty": "Medium", "num": 153},
    "search-in-rotated-sorted-array": {"title": "Search in Rotated Sorted Array", "category": "Binary Search", "difficulty": "Medium", "num": 33},
    "time-based-key-value-store": {"title": "Time Based Key-Value Store", "category": "Binary Search", "difficulty": "Medium", "num": 981},
    "median-of-two-sorted-arrays": {"title": "Median of Two Sorted Arrays", "category": "Binary Search", "difficulty": "Hard", "num": 4},
    "search-insert-position": {"title": "Search Insert Position", "category": "Binary Search", "difficulty": "Easy", "num": 35},
    "guess-number-higher-or-lower": {"title": "Guess Number Higher or Lower", "category": "Binary Search", "difficulty": "Easy", "num": 374},
    "first-bad-version": {"title": "First Bad Version", "category": "Binary Search", "difficulty": "Easy", "num": 278},
    "arranging-coins": {"title": "Arranging Coins", "category": "Binary Search", "difficulty": "Easy", "num": 441},
    "squares-of-a-sorted-array": {"title": "Squares of a Sorted Array", "category": "Binary Search", "difficulty": "Easy", "num": 977},
    "find-peak-element": {"title": "Find Peak Element", "category": "Binary Search", "difficulty": "Medium", "num": 162},
    "single-element-in-a-sorted-array": {"title": "Single Element in a Sorted Array", "category": "Binary Search", "difficulty": "Medium", "num": 540},
    "search-a-2d-matrix-ii": {"title": "Search a 2D Matrix II", "category": "Binary Search", "difficulty": "Medium", "num": 240},
    "capacity-to-ship-packages-within-d-days": {"title": "Capacity To Ship Packages Within D Days", "category": "Binary Search", "difficulty": "Medium", "num": 1011},
    "split-array-largest-sum": {"title": "Split Array Largest Sum", "category": "Binary Search", "difficulty": "Hard", "num": 410},

    # 6. Linked List
    "reverse-linked-list": {"title": "Reverse Linked List", "category": "Linked List", "difficulty": "Easy", "num": 206},
    "merge-two-sorted-lists": {"title": "Merge Two Sorted Lists", "category": "Linked List", "difficulty": "Easy", "num": 21},
    "linked-list-cycle": {"title": "Linked List Cycle", "category": "Linked List", "difficulty": "Easy", "num": 141},
    "reorder-list": {"title": "Reorder List", "category": "Linked List", "difficulty": "Medium", "num": 143},
    "remove-nth-node-from-end-of-list": {"title": "Remove Nth Node From End of List", "category": "Linked List", "difficulty": "Medium", "num": 19},
    "copy-list-with-random-pointer": {"title": "Copy List with Random Pointer", "category": "Linked List", "difficulty": "Medium", "num": 138},
    "add-two-numbers": {"title": "Add Two Numbers", "category": "Linked List", "difficulty": "Medium", "num": 2},
    "find-the-duplicate-number": {"title": "Find the Duplicate Number", "category": "Linked List", "difficulty": "Medium", "num": 287},
    "lru-cache": {"title": "LRU Cache", "category": "Linked List", "difficulty": "Medium", "num": 146},
    "merge-k-sorted-lists": {"title": "Merge k Sorted Lists", "category": "Linked List", "difficulty": "Hard", "num": 23},
    "reverse-nodes-in-k-group": {"title": "Reverse Nodes in k-Group", "category": "Linked List", "difficulty": "Hard", "num": 25},
    "palindrome-linked-list": {"title": "Palindrome Linked List", "category": "Linked List", "difficulty": "Easy", "num": 234},
    "remove-linked-list-elements": {"title": "Remove Linked List Elements", "category": "Linked List", "difficulty": "Easy", "num": 203},
    "middle-of-the-linked-list": {"title": "Middle of the Linked List", "category": "Linked List", "difficulty": "Easy", "num": 876},
    "intersection-of-two-linked-lists": {"title": "Intersection of Two Linked Lists", "category": "Linked List", "difficulty": "Easy", "num": 160},
    "design-linked-list": {"title": "Design Linked List", "category": "Linked List", "difficulty": "Medium", "num": 707},
    "swap-nodes-in-pairs": {"title": "Swap Nodes in Pairs", "category": "Linked List", "difficulty": "Medium", "num": 24},
    "sort-list": {"title": "Sort List", "category": "Linked List", "difficulty": "Medium", "num": 148},
    "rotate-list": {"title": "Rotate List", "category": "Linked List", "difficulty": "Medium", "num": 61},
    "lfu-cache": {"title": "LFU Cache", "category": "Linked List", "difficulty": "Hard", "num": 460},

    # 7. Trees
    "invert-binary-tree": {"title": "Invert Binary Tree", "category": "Trees", "difficulty": "Easy", "num": 226},
    "maximum-depth-of-binary-tree": {"title": "Maximum Depth of Binary Tree", "category": "Trees", "difficulty": "Easy", "num": 104},
    "diameter-of-binary-tree": {"title": "Diameter of Binary Tree", "category": "Trees", "difficulty": "Easy", "num": 543},
    "balanced-binary-tree": {"title": "Balanced Binary Tree", "category": "Trees", "difficulty": "Easy", "num": 110},
    "same-tree": {"title": "Same Tree", "category": "Trees", "difficulty": "Easy", "num": 100},
    "subtree-of-another-tree": {"title": "Subtree of Another Tree", "category": "Trees", "difficulty": "Easy", "num": 572},
    "lowest-common-ancestor-of-a-binary-search-tree": {"title": "Lowest Common Ancestor of a Binary Search Tree", "category": "Trees", "difficulty": "Medium", "num": 235},
    "binary-tree-level-order-traversal": {"title": "Binary Tree Level Order Traversal", "category": "Trees", "difficulty": "Medium", "num": 102},
    "binary-tree-right-side-view": {"title": "Binary Tree Right Side View", "category": "Trees", "difficulty": "Medium", "num": 199},
    "count-good-nodes-in-binary-tree": {"title": "Count Good Nodes in Binary Tree", "category": "Trees", "difficulty": "Medium", "num": 1448},
    "validate-binary-search-tree": {"title": "Validate Binary Search Tree", "category": "Trees", "difficulty": "Medium", "num": 98},
    "kth-smallest-element-in-a-bst": {"title": "Kth Smallest Element in a BST", "category": "Trees", "difficulty": "Medium", "num": 230},
    "construct-binary-tree-from-preorder-and-inorder-traversal": {"title": "Construct Binary Tree from Preorder and Inorder Traversal", "category": "Trees", "difficulty": "Medium", "num": 105},
    "binary-tree-maximum-path-sum": {"title": "Binary Tree Maximum Path Sum", "category": "Trees", "difficulty": "Hard", "num": 124},
    "serialize-and-deserialize-binary-tree": {"title": "Serialize and Deserialize Binary Tree", "category": "Trees", "difficulty": "Hard", "num": 297},

    # 8. Tries
    "implement-trie-prefix-tree": {"title": "Implement Trie (Prefix Tree)", "category": "Tries", "difficulty": "Medium", "num": 208},
    "design-add-and-search-words-data-structure": {"title": "Design Add and Search Words Data Structure", "category": "Tries", "difficulty": "Medium", "num": 211},
    "word-search-ii": {"title": "Word Search II", "category": "Tries", "difficulty": "Hard", "num": 212},

    # 9. Heap / Priority Queue
    "kth-largest-element-in-a-stream": {"title": "Kth Largest Element in a Stream", "category": "Heap / Priority Queue", "difficulty": "Easy", "num": 703},
    "last-stone-weight": {"title": "Last Stone Weight", "category": "Heap / Priority Queue", "difficulty": "Easy", "num": 1046},
    "k-closest-points-to-origin": {"title": "K Closest Points to Origin", "category": "Heap / Priority Queue", "difficulty": "Medium", "num": 973},
    "kth-largest-element-in-an-array": {"title": "Kth Largest Element in an Array", "category": "Heap / Priority Queue", "difficulty": "Medium", "num": 215},
    "task-scheduler": {"title": "Task Scheduler", "category": "Heap / Priority Queue", "difficulty": "Medium", "num": 621},
    "design-twitter": {"title": "Design Twitter", "category": "Heap / Priority Queue", "difficulty": "Medium", "num": 355},
    "find-median-from-data-stream": {"title": "Find Median from Data Stream", "category": "Heap / Priority Queue", "difficulty": "Hard", "num": 295},

    # 10. Backtracking
    "subsets": {"title": "Subsets", "category": "Backtracking", "difficulty": "Medium", "num": 78},
    "combination-sum": {"title": "Combination Sum", "category": "Backtracking", "difficulty": "Medium", "num": 39},
    "permutations": {"title": "Permutations", "category": "Backtracking", "difficulty": "Medium", "num": 46},
    "subsets-ii": {"title": "Subsets II", "category": "Backtracking", "difficulty": "Medium", "num": 90},
    "combination-sum-ii": {"title": "Combination Sum II", "category": "Backtracking", "difficulty": "Medium", "num": 40},
    "word-search": {"title": "Word Search", "category": "Backtracking", "difficulty": "Medium", "num": 79},
    "palindrome-partitioning": {"title": "Palindrome Partitioning", "category": "Backtracking", "difficulty": "Medium", "num": 131},
    "letter-combinations-of-a-phone-number": {"title": "Letter Combinations of a Phone Number", "category": "Backtracking", "difficulty": "Medium", "num": 17},
    "n-queens": {"title": "N-Queens", "category": "Backtracking", "difficulty": "Hard", "num": 51},

    # 11. Graphs
    "number-of-islands": {"title": "Number of Islands", "category": "Graphs", "difficulty": "Medium", "num": 200},
    "max-area-of-island": {"title": "Max Area of Island", "category": "Graphs", "difficulty": "Medium", "num": 695},
    "clone-graph": {"title": "Clone Graph", "category": "Graphs", "difficulty": "Medium", "num": 133},
    "walls-and-gates": {"title": "Walls and Gates", "category": "Graphs", "difficulty": "Medium", "num": 286},
    "rotting-oranges": {"title": "Rotting Oranges", "category": "Graphs", "difficulty": "Medium", "num": 994},
    "pacific-atlantic-water-flow": {"title": "Pacific Atlantic Water Flow", "category": "Graphs", "difficulty": "Medium", "num": 417},
    "surrounded-regions": {"title": "Surrounded Regions", "category": "Graphs", "difficulty": "Medium", "num": 130},
    "course-schedule": {"title": "Course Schedule", "category": "Graphs", "difficulty": "Medium", "num": 207},
    "course-schedule-ii": {"title": "Course Schedule II", "category": "Graphs", "difficulty": "Medium", "num": 210},
    "graph-valid-tree": {"title": "Graph Valid Tree", "category": "Graphs", "difficulty": "Medium", "num": 261},
    "number-of-connected-components-in-an-undirected-graph": {"title": "Number of Connected Components in an Undirected Graph", "category": "Graphs", "difficulty": "Medium", "num": 323},
    "redundant-connection": {"title": "Redundant Connection", "category": "Graphs", "difficulty": "Medium", "num": 684},
    "word-ladder": {"title": "Word Ladder", "category": "Graphs", "difficulty": "Hard", "num": 127},

    # 12. Advanced Graphs
    "reconstruct-itinerary": {"title": "Reconstruct Itinerary", "category": "Advanced Graphs", "difficulty": "Hard", "num": 332},
    "min-cost-to-connect-all-points": {"title": "Min Cost to Connect All Points", "category": "Advanced Graphs", "difficulty": "Medium", "num": 1584},
    "network-delay-time": {"title": "Network Delay Time", "category": "Advanced Graphs", "difficulty": "Medium", "num": 743},
    "swim-in-rising-water": {"title": "Swim in Rising Water", "category": "Advanced Graphs", "difficulty": "Hard", "num": 778},
    "alien-dictionary": {"title": "Alien Dictionary", "category": "Advanced Graphs", "difficulty": "Hard", "num": 269},
    "cheapest-flights-within-k-stops": {"title": "Cheapest Flights Within K Stops", "category": "Advanced Graphs", "difficulty": "Medium", "num": 787},

    # 13. 1-D Dynamic Programming
    "climbing-stairs": {"title": "Climbing Stairs", "category": "1-D Dynamic Programming", "difficulty": "Easy", "num": 70},
    "min-cost-climbing-stairs": {"title": "Min Cost Climbing Stairs", "category": "1-D Dynamic Programming", "difficulty": "Easy", "num": 746},
    "house-robber": {"title": "House Robber", "category": "1-D Dynamic Programming", "difficulty": "Medium", "num": 198},
    "house-robber-ii": {"title": "House Robber II", "category": "1-D Dynamic Programming", "difficulty": "Medium", "num": 213},
    "longest-palindromic-substring": {"title": "Longest Palindromic Substring", "category": "1-D Dynamic Programming", "difficulty": "Medium", "num": 5},
    "palindromic-substrings": {"title": "Palindromic Substrings", "category": "1-D Dynamic Programming", "difficulty": "Medium", "num": 647},
    "decode-ways": {"title": "Decode Ways", "category": "1-D Dynamic Programming", "difficulty": "Medium", "num": 91},
    "coin-change": {"title": "Coin Change", "category": "1-D Dynamic Programming", "difficulty": "Medium", "num": 322},
    "maximum-product-subarray": {"title": "Maximum Product Subarray", "category": "1-D Dynamic Programming", "difficulty": "Medium", "num": 152},
    "word-break": {"title": "Word Break", "category": "1-D Dynamic Programming", "difficulty": "Medium", "num": 139},
    "longest-increasing-subsequence": {"title": "Longest Increasing Subsequence", "category": "1-D Dynamic Programming", "difficulty": "Medium", "num": 300},
    "partition-equal-subset-sum": {"title": "Partition Equal Subset Sum", "category": "1-D Dynamic Programming", "difficulty": "Medium", "num": 416},

    # 14. 2-D Dynamic Programming
    "unique-paths": {"title": "Unique Paths", "category": "2-D Dynamic Programming", "difficulty": "Medium", "num": 62},
    "longest-common-subsequence": {"title": "Longest Common Subsequence", "category": "2-D Dynamic Programming", "difficulty": "Medium", "num": 1143},
    "best-time-to-buy-and-sell-stock-with-cooldown": {"title": "Best Time to Buy and Sell Stock with Cooldown", "category": "2-D Dynamic Programming", "difficulty": "Medium", "num": 309},
    "coin-change-ii": {"title": "Coin Change II", "category": "2-D Dynamic Programming", "difficulty": "Medium", "num": 518},
    "target-sum": {"title": "Target Sum", "category": "2-D Dynamic Programming", "difficulty": "Medium", "num": 494},
    "interleaving-string": {"title": "Interleaving String", "category": "2-D Dynamic Programming", "difficulty": "Medium", "num": 97},
    "longest-increasing-path-in-a-matrix": {"title": "Longest Increasing Path in a Matrix", "category": "2-D Dynamic Programming", "difficulty": "Hard", "num": 329},
    "distinct-subsequences": {"title": "Distinct Subsequences", "category": "2-D Dynamic Programming", "difficulty": "Hard", "num": 115},
    "edit-distance": {"title": "Edit Distance", "category": "2-D Dynamic Programming", "difficulty": "Medium", "num": 72},
    "burst-balloons": {"title": "Burst Balloons", "category": "2-D Dynamic Programming", "difficulty": "Hard", "num": 312},
    "regular-expression-matching": {"title": "Regular Expression Matching", "category": "2-D Dynamic Programming", "difficulty": "Hard", "num": 10},

    # 15. Greedy
    "maximum-subarray": {"title": "Maximum Subarray", "category": "Greedy", "difficulty": "Medium", "num": 53},
    "jump-game": {"title": "Jump Game", "category": "Greedy", "difficulty": "Medium", "num": 55},
    "jump-game-ii": {"title": "Jump Game II", "category": "Greedy", "difficulty": "Medium", "num": 45},
    "gas-station": {"title": "Gas Station", "category": "Greedy", "difficulty": "Medium", "num": 134},
    "hand-of-straights": {"title": "Hand of Straights", "category": "Greedy", "difficulty": "Medium", "num": 846},
    "merge-triplets-to-form-target-triplet": {"title": "Merge Triplets to Form Target Triplet", "category": "Greedy", "difficulty": "Medium", "num": 1899},
    "partition-labels": {"title": "Partition Labels", "category": "Greedy", "difficulty": "Medium", "num": 763},
    "valid-parenthesis-string": {"title": "Valid Parenthesis String", "category": "Greedy", "difficulty": "Medium", "num": 678},

    # 16. Intervals
    "insert-interval": {"title": "Insert Interval", "category": "Intervals", "difficulty": "Medium", "num": 57},
    "merge-intervals": {"title": "Merge Intervals", "category": "Intervals", "difficulty": "Medium", "num": 56},
    "non-overlapping-intervals": {"title": "Non-overlapping Intervals", "category": "Intervals", "difficulty": "Medium", "num": 435},
    "meeting-rooms": {"title": "Meeting Rooms", "category": "Intervals", "difficulty": "Easy", "num": 252},
    "meeting-rooms-ii": {"title": "Meeting Rooms II", "category": "Intervals", "difficulty": "Medium", "num": 253},
    "minimum-interval-to-include-each-query": {"title": "Minimum Interval to Include Each Query", "category": "Intervals", "difficulty": "Hard", "num": 1851},

    # 17. Math & Geometry
    "rotate-image": {"title": "Rotate Image", "category": "Math & Geometry", "difficulty": "Medium", "num": 48},
    "spiral-matrix": {"title": "Spiral Matrix", "category": "Math & Geometry", "difficulty": "Medium", "num": 54},
    "set-matrix-zeroes": {"title": "Set Matrix Zeroes", "category": "Math & Geometry", "difficulty": "Medium", "num": 73},
    "happy-number": {"title": "Happy Number", "category": "Math & Geometry", "difficulty": "Easy", "num": 202},
    "plus-one": {"title": "Plus One", "category": "Math & Geometry", "difficulty": "Easy", "num": 66},
    "powx-n": {"title": "Pow(x, n)", "category": "Math & Geometry", "difficulty": "Medium", "num": 50},
    "multiply-strings": {"title": "Multiply Strings", "category": "Math & Geometry", "difficulty": "Medium", "num": 43},
    "detect-squares": {"title": "Detect Squares", "category": "Math & Geometry", "difficulty": "Medium", "num": 2013},

    # 18. Bit Manipulation
    "single-number": {"title": "Single Number", "category": "Bit Manipulation", "difficulty": "Easy", "num": 136},
    "number-of-1-bits": {"title": "Number of 1 Bits", "category": "Bit Manipulation", "difficulty": "Easy", "num": 191},
    "counting-bits": {"title": "Counting Bits", "category": "Bit Manipulation", "difficulty": "Easy", "num": 338},
    "reverse-bits": {"title": "Reverse Bits", "category": "Bit Manipulation", "difficulty": "Easy", "num": 190},
    "missing-number": {"title": "Missing Number", "category": "Bit Manipulation", "difficulty": "Easy", "num": 268},
    "sum-of-two-integers": {"title": "Sum of Two Integers", "category": "Bit Manipulation", "difficulty": "Medium", "num": 371},
    "reverse-integer": {"title": "Reverse Integer", "category": "Bit Manipulation", "difficulty": "Medium", "num": 7},
    "single-number-ii": {"title": "Single Number II", "category": "Bit Manipulation", "difficulty": "Medium", "num": 137},
    "bitwise-and-of-numbers-range": {"title": "Bitwise AND of Numbers Range", "category": "Bit Manipulation", "difficulty": "Medium", "num": 201},
    # Additional Canonical Extensions
    "subarray-sum-equals-k": {"title": "Subarray Sum Equals K", "category": "Arrays & Hashing", "difficulty": "Medium", "num": 560},
    "first-missing-positive": {"title": "First Missing Positive", "category": "Arrays & Hashing", "difficulty": "Hard", "num": 41},
    "contiguous-array": {"title": "Contiguous Array", "category": "Arrays & Hashing", "difficulty": "Medium", "num": 525},
    "grid-game": {"title": "Grid Game", "category": "Arrays & Hashing", "difficulty": "Medium", "num": 2017},
    "array-with-elements-not-equal-to-average-of-neighbors": {"title": "Array With Elements Not Equal to Average of Neighbors", "category": "Two Pointers", "difficulty": "Medium", "num": 1968},
    "rotate-string": {"title": "Rotate String", "category": "Two Pointers", "difficulty": "Easy", "num": 796},
    "minimum-operations-to-reduce-x-to-zero": {"title": "Minimum Operations to Reduce X to Zero", "category": "Sliding Window", "difficulty": "Medium", "num": 1658},
    "subarrays-with-k-different-integers": {"title": "Subarrays with K Different Integers", "category": "Sliding Window", "difficulty": "Hard", "num": 992},
    "simplify-path": {"title": "Simplify Path", "category": "Stack", "difficulty": "Medium", "num": 71},
    "remove-k-digits": {"title": "Remove K Digits", "category": "Stack", "difficulty": "Medium", "num": 402},
    "search-in-rotated-sorted-array-ii": {"title": "Search in Rotated Sorted Array II", "category": "Binary Search", "difficulty": "Medium", "num": 81},
    "find-minimum-in-rotated-sorted-array-ii": {"title": "Find Minimum in Rotated Sorted Array II", "category": "Binary Search", "difficulty": "Hard", "num": 154},
    "split-array-largest-sum": {"title": "Split Array Largest Sum", "category": "Binary Search", "difficulty": "Hard", "num": 410},
    "swap-nodes-in-pairs": {"title": "Swap Nodes in Pairs", "category": "Linked List", "difficulty": "Medium", "num": 24},
    "reverse-nodes-in-k-group": {"title": "Reverse Nodes in k-Group", "category": "Linked List", "difficulty": "Hard", "num": 25},
    "rotate-list": {"title": "Rotate List", "category": "Linked List", "difficulty": "Medium", "num": 61},
    "partition-list": {"title": "Partition List", "category": "Linked List", "difficulty": "Medium", "num": 86},
    "populating-next-right-pointers-in-each-node": {"title": "Populating Next Right Pointers in Each Node", "category": "Trees", "difficulty": "Medium", "num": 116},
    "sum-root-to-leaf-numbers": {"title": "Sum Root to Leaf Numbers", "category": "Trees", "difficulty": "Medium", "num": 129},
    "path-sum-ii": {"title": "Path Sum II", "category": "Trees", "difficulty": "Medium", "num": 113},
    "reorganize-string": {"title": "Reorganize String", "category": "Heap / Priority Queue", "difficulty": "Medium", "num": 767},
    "single-threaded-cpu": {"title": "Single-Threaded CPU", "category": "Heap / Priority Queue", "difficulty": "Medium", "num": 1834},
    "find-median-from-data-stream": {"title": "Find Median from Data Stream", "category": "Heap / Priority Queue", "difficulty": "Hard", "num": 295},
    "permutations-ii": {"title": "Permutations II", "category": "Backtracking", "difficulty": "Medium", "num": 47},
    "combinations": {"title": "Combinations", "category": "Backtracking", "difficulty": "Medium", "num": 77},
    "keys-and-rooms": {"title": "Keys and Rooms", "category": "Graphs", "difficulty": "Medium", "num": 841},
    "find-eventual-safe-states": {"title": "Find Eventual Safe States", "category": "Graphs", "difficulty": "Medium", "num": 802},
    "minimum-fuel-cost-to-report-to-the-capital": {"title": "Minimum Fuel Cost to Report to the Capital", "category": "Graphs", "difficulty": "Medium", "num": 2477},
    "perfect-squares": {"title": "Perfect Squares", "category": "1-D Dynamic Programming", "difficulty": "Medium", "num": 279},
    "combination-sum-iv": {"title": "Combination Sum IV", "category": "1-D Dynamic Programming", "difficulty": "Medium", "num": 377},
    "interleaving-string": {"title": "Interleaving String", "category": "2-D Dynamic Programming", "difficulty": "Medium", "num": 97},
    "distinct-subsequences": {"title": "Distinct Subsequences", "category": "2-D Dynamic Programming", "difficulty": "Hard", "num": 115},
    "maximum-product-subarray": {"title": "Maximum Product Subarray", "category": "1-D Dynamic Programming", "difficulty": "Medium", "num": 152},
    "coin-change-ii": {"title": "Coin Change II", "category": "2-D Dynamic Programming", "difficulty": "Medium", "num": 518},
    "longest-increasing-path-in-a-matrix": {"title": "Longest Increasing Path in a Matrix", "category": "2-D Dynamic Programming", "difficulty": "Hard", "num": 329},
    "n-queens": {"title": "N-Queens", "category": "Backtracking", "difficulty": "Hard", "num": 51},
    "gas-station": {"title": "Gas Station", "category": "Greedy", "difficulty": "Medium", "num": 134},
    "hand-of-straights": {"title": "Hand of Straights", "category": "Greedy", "difficulty": "Medium", "num": 846},
    "insert-interval": {"title": "Insert Interval", "category": "Intervals", "difficulty": "Medium", "num": 57},
    "find-all-anagrams-in-a-string": {"title": "Find All Anagrams in a String", "category": "Sliding Window", "difficulty": "Medium", "num": 438},
    "path-sum-iii": {"title": "Path Sum III", "category": "Trees", "difficulty": "Medium", "num": 437},
    "all-paths-from-source-to-target": {"title": "All Paths From Source to Target", "category": "Graphs", "difficulty": "Medium", "num": 797},
    "network-delay-time": {"title": "Network Delay Time", "category": "Advanced Graphs", "difficulty": "Medium", "num": 743},
    "snakes-and-ladders": {"title": "Snakes and Ladders", "category": "Graphs", "difficulty": "Medium", "num": 909},
    "rotting-oranges": {"title": "Rotting Oranges", "category": "Graphs", "difficulty": "Medium", "num": 994},
    "open-the-lock": {"title": "Open the Lock", "category": "Graphs", "difficulty": "Medium", "num": 752},
    "minimum-window-subsequence": {"title": "Minimum Window Subsequence", "category": "Sliding Window", "difficulty": "Hard", "num": 727},
    "sliding-puzzle": {"title": "Sliding Puzzle", "category": "Advanced Graphs", "difficulty": "Hard", "num": 773},
}

# Lookup indices for fast matching
_NORMALIZED_TITLE_INDEX: Dict[str, str] = {}
_PROBLEM_NUM_INDEX: Dict[int, str] = {}

for slug, meta in NEETCODE_250_DATA.items():
    norm_title = re.sub(r"[^\w]", "", meta["title"].lower())
    _NORMALIZED_TITLE_INDEX[norm_title] = slug
    if "num" in meta:
        _PROBLEM_NUM_INDEX[meta["num"]] = slug


def normalize_slug(text: str) -> str:
    """Clean problem name or title into a standard slug."""
    if not text:
        return ""
    clean = re.sub(r"^\d+[\.\-\s_]+", "", text.strip())
    clean = re.sub(r"[\(\[\{](?:Easy|Medium|Hard)[\)\]\}]", "", clean, flags=re.IGNORECASE).strip()
    clean = re.sub(r"[^\w\s-]", "", clean).strip()
    return re.sub(r"[\s_]+", "-", clean).lower().strip("-")


def is_neetcode_250(slug: Optional[str] = None, title: Optional[str] = None, problem_number: Optional[int] = None) -> bool:
    """Determine if a problem belongs to the NeetCode 250 curriculum."""
    if slug and normalize_slug(slug) in NEETCODE_250_DATA:
        return True
    if problem_number and problem_number in _PROBLEM_NUM_INDEX:
        return True
    if title:
        norm_title = re.sub(r"[^\w]", "", title.lower())
        if norm_title in _NORMALIZED_TITLE_INDEX:
            return True
        norm_slug = normalize_slug(title)
        if norm_slug in NEETCODE_250_DATA:
            return True
    return False


def get_neetcode_details(
    slug: Optional[str] = None,
    title: Optional[str] = None,
    problem_number: Optional[int] = None,
) -> Optional[Dict[str, Any]]:
    """Retrieve NeetCode 250 metadata for a problem."""
    target_slug = None
    if slug:
        n_slug = normalize_slug(slug)
        if n_slug in NEETCODE_250_DATA:
            target_slug = n_slug
    if not target_slug and problem_number and problem_number in _PROBLEM_NUM_INDEX:
        target_slug = _PROBLEM_NUM_INDEX[problem_number]
    if not target_slug and title:
        norm_title = re.sub(r"[^\w]", "", title.lower())
        if norm_title in _NORMALIZED_TITLE_INDEX:
            target_slug = _NORMALIZED_TITLE_INDEX[norm_title]
        else:
            n_slug = normalize_slug(title)
            if n_slug in NEETCODE_250_DATA:
                target_slug = n_slug

    if target_slug and target_slug in NEETCODE_250_DATA:
        res = dict(NEETCODE_250_DATA[target_slug])
        res["slug"] = target_slug
        res["pattern"] = res["category"]
        return res
    return None


def classify_leetcode_track(
    problem_title: str,
    problem_slug: str,
    commit_message: str = "",
    readme_content: str = "",
) -> Dict[str, Any]:
    """Classify a LeetCode problem into its primary track:

    - 'NeetCode 250'
    - 'Daily Challenge'
    - 'Contest'
    - 'Practice'
    """
    text_corpus = f"{problem_title} {problem_slug} {commit_message} {readme_content}".lower()

    # 1. Check for Contest participation (Weekly Contest XXX, Biweekly Contest XXX, Q1-Q4)
    contest_match = re.search(r"(weekly|biweekly)\s+contest\s*(\d+)", text_corpus, re.IGNORECASE)
    if contest_match:
        c_type = contest_match.group(1).title()
        c_num = contest_match.group(2)
        contest_name = f"{c_type} Contest {c_num}"
        return {
            "track": "Contest",
            "contest_name": contest_name,
            "category": f"Contest: {contest_name}",
            "is_neetcode_250": False,
            "is_daily": False,
            "is_contest": True,
            "pattern": None,
        }

    # 2. Check for NeetCode 250 curriculum
    nc_details = get_neetcode_details(slug=problem_slug, title=problem_title)
    if nc_details:
        # Also check if user solved it as part of a daily challenge
        is_daily = bool(re.search(r"\b(daily|potd|daily problem|daily challenge)\b", text_corpus, re.IGNORECASE))
        return {
            "track": "NeetCode 250",
            "contest_name": None,
            "category": nc_details["category"],
            "is_neetcode_250": True,
            "is_daily": is_daily,
            "is_contest": False,
            "pattern": nc_details["category"],
            "neetcode_details": nc_details,
        }

    # 3. Check for Daily Challenge
    if re.search(r"\b(daily|potd|daily problem|daily challenge|problem of the day)\b", text_corpus, re.IGNORECASE):
        return {
            "track": "Daily Challenge",
            "contest_name": None,
            "category": "Daily Challenge",
            "is_neetcode_250": False,
            "is_daily": True,
            "is_contest": False,
            "pattern": None,
        }

    # 4. General Practice
    return {
        "track": "Practice",
        "contest_name": None,
        "category": "Algorithmic Practice",
        "is_neetcode_250": False,
        "is_daily": False,
        "is_contest": False,
        "pattern": None,
    }
