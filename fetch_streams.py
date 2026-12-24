import json, os, re
from datetime import datetime, timezone, timedelta
from playwright.sync_api import sync_playwright

DATA_FILE = "data.json"
WIB = timezone(timedelta(hours=7))
BASE = "https://" + "open." + "spotify.com"

SOURCES = {
    "debut": f"{BASE}/album/5eyZZoQEFQWRHkV2xgAeBw",
    "fearless_og": f"{BASE}/album/2gP2LMVcIFgVczSJqn340t",
    "fearless_jp": f"{BASE}/album/3Mvk2LKxfhc2KVSnDYC40I",
    "fearless_tv": f"{BASE}/album/4hDok0OAJd57SGIT8xuWJH",
    "twaf_og": f"{BASE}/album/7cfhaRiLqBzuAzc6Q24nyW",
    "speak_now_dlx": f"{BASE}/album/6S6JQWzUrJVcJLK4fi74Fw",
    "more_fearless_ep": f"{BASE}/album/6MMVrrxnNgGKg04ze1Pemw",
    "speak_now_tv": f"{BASE}/album/5AEDGbliTTfjOB8TSm1sxt",
    "red_og": f"{BASE}/album/1KVKqWeRuXsJDLTW0VuD29",
    "red_tv": f"{BASE}/album/6kZ42qRrzov54LcAk4onW9",
    "ronan_og": f"{BASE}/album/4T5606j6qpkQrWlwbKPLOp",
    "more_red_ep": f"{BASE}/album/1qEs8XpGGduMUF7jfAs5l3",
    "eyes_open_og": f"{BASE}/track/7wjbSn8QHsxqKXU5M0jXGM",
    "safe_and_sound_og": f"{BASE}/track/0z9UVN8VBHJ9HdfYsOuuNf",
    "1989_og": f"{BASE}/album/1yGbNOtRIgdIiGHOEBaZWf",
    "1989_tv": f"{BASE}/album/1o59UpKw81iHR0HPiSkJR0",
    "bad_blood_og": f"{BASE}/album/1Tv3rrFNdXGtTeP1plX2xE",
    "reputation": f"{BASE}/album/6DEjYFkNZh67HP7R9PSZvv",
    "lover": f"{BASE}/album/1NAmidJlEaVgA3MpcPFYGq",
    "aotgylb": f"{BASE}/album/1Uauz6ql2dIPvIOH4JiuhD",
    "lover_remix": f"{BASE}/album/2UfvnX1YYeC2cExMQTMbXC",
    "folklore": f"{BASE}/album/1pzvBxYgT6OVwJLtHkrdQK",
    "evermore": f"{BASE}/album/6AORtDjduMM3bupSWzbTSG",
    "midnights": f"{BASE}/album/1fnJ7k0bllNfL1kVdNVW1A",
    "ylm": f"{BASE}/album/5q3jthpn2h59P7pe2gmAl7",
    "ttpd": f"{BASE}/album/5H7ixXZfsNMGbIE5OBSpcb",
    "showgirl": f"{BASE}/album/4hF2gTGuPYlykYuphDxi8J",
    "crazier": f"{BASE}/track/5vyxXfD5gLlyPxGZMEjtmd",
    "two_is_better": f"{BASE}/track/1MaqkdFNIKPdpQGDzme5ss",
    "both_of_us": f"{BASE}/track/3r9bgSJlJz2zlevcBRYXko",
    "highway_dont_care": f"{BASE}/track/60hGQrn24APqEFSLObLeDc",
    "sweeter_than_fiction": f"{BASE}/album/11e4xCXllbvk8pWc1cCas1",
    "idwlf": f"{BASE}/track/2y5aJvzXhHPA94U5GFAcXe",
    "september": f"{BASE}/album/74utZeTCeaXy01BjOddyv8",
    "babe": f"{BASE}/track/7FFfYM4JE1vj5n4rhHxg8q",
    "beautiful_ghosts": f"{BASE}/track/2evEoQAhIMaa9PfjTT5skG",
    "christmas_tree_farm": f"{BASE}/album/5JnnrTE35MQagEnEkFthiF",
    "macavity": f"{BASE}/track/5zOKuItOTZhRCGtPrDYmlj",
    "only_the_young": f"{BASE}/album/5LGsh3kexUfi3qkIIxb8vK",
    "gasoline": f"{BASE}/track/2bzUVEvpZ7At5cYz1kOLI9",
    "renegade": f"{BASE}/track/73W5aXorr5vxrySFcoZqIN",
    "birch": f"{BASE}/track/7wo2UNeQBowm28hfAJsEMz",
    "joker_queen": f"{BASE}/track/2dk3qSc7779ecP8w6rNoT9",
    "carolina": f"{BASE}/track/4axSuOg3BqsowKjRpj59RU",
    "the_alcott": f"{BASE}/track/6INztpNwOTlfSKTuPo0HOP",
    "us": f"{BASE}/track/0hhzNPE68LWLfgZwdpxVdR",
    "i_knew_it": f"{BASE}/album/3ZLIShtR6Fjs4nTWFpBUB6",
    "holiday_ep": f"{BASE}/album/7vzYp7FrKnTRoktBYsx9SF",
}

CATALOG = [
    # 1. Taylor Swift (Debut - 14 tracks, excluding Pop Version)
    ("Taylor Swift", "1", "Tim McGraw", ("debut", 0), None),
    ("Taylor Swift", "2", "Picture To Burn", ("debut", 1), None),
    ("Taylor Swift", "3", "Teardrops On My Guitar", ("debut", 2), None),
    ("Taylor Swift", "4", "A Place in this World", ("debut", 3), None),
    ("Taylor Swift", "5", "Cold As You", ("debut", 4), None),
    ("Taylor Swift", "6", "The Outside", ("debut", 5), None),
    ("Taylor Swift", "7", "Tied Together with a Smile", ("debut", 6), None),
    ("Taylor Swift", "8", "Stay Beautiful", ("debut", 7), None),
    ("Taylor Swift", "9", "Should've Said No", ("debut", 8), None),
    ("Taylor Swift", "10", "Mary's Song (Oh My My My)", ("debut", 9), None),
    ("Taylor Swift", "11", "Our Song", ("debut", 10), None),
    ("Taylor Swift", "12", "I'm Only Me When I'm With You", ("debut", 11), None),
    ("Taylor Swift", "13", "Invisible", ("debut", 12), None),
    ("Taylor Swift", "14", "A Perfectly Good Heart", ("debut", 13), None),

    # 2. Fearless (27 tracks: OG + TV combined)
    ("Fearless", "1", "Fearless", ("fearless_og", 6), ("fearless_tv", 0)),
    ("Fearless", "2", "Fifteen", ("fearless_og", 7), ("fearless_tv", 1)),
    ("Fearless", "3", "Love Story", ("fearless_og", 8), ("fearless_tv", 2)),
    ("Fearless", "4", "Hey Stephen", ("fearless_og", 9), ("fearless_tv", 3)),
    ("Fearless", "5", "White Horse", ("fearless_og", 10), ("fearless_tv", 4)),
    ("Fearless", "6", "You Belong With Me", ("fearless_og", 11), ("fearless_tv", 5)),
    ("Fearless", "7", "Breathe (feat. Colbie Caillat)", ("fearless_og", 12), ("fearless_tv", 6)),
    ("Fearless", "8", "Tell Me Why", ("fearless_og", 13), ("fearless_tv", 7)),
    ("Fearless", "9", "You’re Not Sorry", ("fearless_og", 14), ("fearless_tv", 8)),
    ("Fearless", "10", "The Way I Loved You", ("fearless_og", 15), ("fearless_tv", 9)),
    ("Fearless", "11", "Forever & Always", ("fearless_og", 16), ("fearless_tv", 10)),
    ("Fearless", "12", "The Best Day", ("fearless_og", 17), ("fearless_tv", 11)),
    ("Fearless", "13", "Change", ("fearless_og", 18), ("fearless_tv", 12)),
    ("Fearless", "14", "Jump Then Fall", ("fearless_og", 0), ("fearless_tv", 13)),
    ("Fearless", "15", "Untouchable", ("fearless_og", 1), ("fearless_tv", 14)),
    ("Fearless", "16", "Forever & Always (Piano Version)", ("fearless_og", 2), ("fearless_tv", 15)),
    ("Fearless", "17", "Come In With The Rain", ("fearless_og", 3), ("fearless_tv", 16)),
    ("Fearless", "18", "Superstar", ("fearless_og", 4), ("fearless_tv", 17)),
    ("Fearless", "19", "The Other Side Of The Door", ("fearless_og", 5), ("fearless_tv", 18)),
    ("Fearless", "20", "Today Was A Fairytale", ("twaf_og", 0), ("fearless_tv", 19)),
    ("Fearless", "21", "You All Over Me (feat. Maren Morris) (From The Vault)", None, ("fearless_tv", 20)),
    ("Fearless", "22", "Mr. Perfectly Fine (From The Vault)", None, ("fearless_tv", 21)),
    ("Fearless", "23", "We Were Happy (From The Vault)", None, ("fearless_tv", 22)),
    ("Fearless", "24", "That’s When (feat. Keith Urban) (From The Vault)", None, ("fearless_tv", 23)),
    ("Fearless", "25", "Don’t You (From The Vault)", None, ("fearless_tv", 24)),
    ("Fearless", "26", "Bye Bye Baby (From The Vault)", None, ("fearless_tv", 25)),
    ("Fearless", "—", "If This Was A Movie", ("speak_now_dlx", 15), ("more_fearless_ep", 4)),

    # Speak Now (22 tracks: OG + TV combined)
    ("Speak Now", "1", "Mine", ("speak_now_dlx", 19), ("speak_now_tv", 0)),
    ("Speak Now", "2", "Sparks Fly", ("speak_now_dlx", 1), ("speak_now_tv", 1)),
    ("Speak Now", "3", "Back To December", ("speak_now_dlx", 2), ("speak_now_tv", 2)),
    ("Speak Now", "4", "Speak Now", ("speak_now_dlx", 3), ("speak_now_tv", 3)),
    ("Speak Now", "5", "Dear John", ("speak_now_dlx", 4), ("speak_now_tv", 4)),
    ("Speak Now", "6", "Mean", ("speak_now_dlx", 5), ("speak_now_tv", 5)),
    ("Speak Now", "7", "The Story Of Us", ("speak_now_dlx", 21), ("speak_now_tv", 6)),
    ("Speak Now", "8", "Never Grow Up", ("speak_now_dlx", 7), ("speak_now_tv", 7)),
    ("Speak Now", "9", "Enchanted", ("speak_now_dlx", 8), ("speak_now_tv", 8)),
    ("Speak Now", "10", "Better Than Revenge", ("speak_now_dlx", 9), ("speak_now_tv", 9)),
    ("Speak Now", "11", "Innocent", ("speak_now_dlx", 10), ("speak_now_tv", 10)),
    ("Speak Now", "12", "Haunted", ("speak_now_dlx", 11), ("speak_now_tv", 11)),
    ("Speak Now", "13", "Last Kiss", ("speak_now_dlx", 12), ("speak_now_tv", 12)),
    ("Speak Now", "14", "Long Live", ("speak_now_dlx", 13), ("speak_now_tv", 13)),
    ("Speak Now", "15", "Ours", ("speak_now_dlx", 14), ("speak_now_tv", 14)),
    ("Speak Now", "16", "Superman", ("speak_now_dlx", 16), ("speak_now_tv", 15)),
    ("Speak Now", "17", "Electric Touch (feat. Fall Out Boy) (From The Vault)", None, ("speak_now_tv", 16)),
    ("Speak Now", "18", "When Emma Falls in Love (From The Vault)", None, ("speak_now_tv", 17)),
    ("Speak Now", "19", "I Can See You (From The Vault)", None, ("speak_now_tv", 18)),
    ("Speak Now", "20", "Castles Crumbling (feat. Hayley Williams) (From The Vault)", None, ("speak_now_tv", 19)),
    ("Speak Now", "21", "Foolish One (From The Vault)", None, ("speak_now_tv", 20)),
    ("Speak Now", "22", "Timeless (From The Vault)", None, ("speak_now_tv", 21)),

    # Red (30 album tracks + Eyes Open + Safe & Sound)
    ("Red", "1", "State Of Grace", ("red_og", 0), ("red_tv", 0)),
    ("Red", "2", "Red", ("red_og", 1), ("red_tv", 1)),
    ("Red", "3", "Treacherous", ("red_og", 2), ("red_tv", 2)),
    ("Red", "4", "I Knew You Were Trouble", ("red_og", 3), ("red_tv", 3)),
    ("Red", "5", "All Too Well", ("red_og", 4), ("red_tv", 4)),
    ("Red", "6", "22", ("red_og", 5), ("red_tv", 5)),
    ("Red", "7", "I Almost Do", ("red_og", 6), ("red_tv", 6)),
    ("Red", "8", "We Are Never Ever Getting Back Together", ("red_og", 7), ("red_tv", 7)),
    ("Red", "9", "Stay Stay Stay", ("red_og", 8), ("red_tv", 8)),
    ("Red", "10", "The Last Time (feat. Gary Lightbody)", ("red_og", 9), ("red_tv", 9)),
    ("Red", "11", "Holy Ground", ("red_og", 10), ("red_tv", 10)),
    ("Red", "12", "Sad Beautiful Tragic", ("red_og", 11), ("red_tv", 11)),
    ("Red", "13", "The Lucky One", ("red_og", 12), ("red_tv", 12)),
    ("Red", "14", "Everything Has Changed (feat. Ed Sheeran)", ("red_og", 13), ("red_tv", 13)),
    ("Red", "15", "Starlight", ("red_og", 14), ("red_tv", 14)),
    ("Red", "16", "Begin Again", ("red_og", 15), ("red_tv", 15)),
    ("Red", "17", "The Moment I Knew", ("red_og", 16), ("red_tv", 16)),
    ("Red", "18", "Come Back...Be Here", ("red_og", 17), ("red_tv", 17)),
    ("Red", "19", "Girl At Home", ("red_og", 18), ("red_tv", 18)),
    ("Red", "20", "State Of Grace (Acoustic Version)", ("red_og", 21), ("red_tv", 19)),
    ("Red", "21", "Ronan", ("ronan_og", 0), ("red_tv", 20)),
    ("Red", "22", "Better Man (From The Vault)", None, ("red_tv", 21)),
    ("Red", "23", "Nothing New (feat. Phoebe Bridgers) (From The Vault)", None, ("red_tv", 22)),
    ("Red", "24", "Babe (From The Vault)", None, ("red_tv", 23)),
    ("Red", "25", "Message In A Bottle (From The Vault)", None, ("red_tv", 24)),
    ("Red", "26", "I Bet You Think About Me (feat. Chris Stapleton) (From The Vault)", None, ("red_tv", 25)),
    ("Red", "27", "Forever Winter (From The Vault)", None, ("red_tv", 26)),
    ("Red", "28", "Run (feat. Ed Sheeran) (From The Vault)", None, ("red_tv", 27)),
    ("Red", "29", "The Very First Night (From The Vault)", None, ("red_tv", 28)),
    ("Red", "30", "All Too Well (10 Minute Version) (From The Vault)", None, ("red_tv", 29)),
    ("Red", "—", "Eyes Open", ("eyes_open_og", 0), ("more_red_ep", 4)),
    ("Red", "—", "Safe & Sound (feat. Joy Williams and John Paul White)", ("safe_and_sound_og", 0), ("more_red_ep", 5)),

    # 1989 (22 tracks: OG + TV combined, including Bad Blood Remix at #22)
    ("1989", "1", "Welcome To New York", ("1989_og", 0), ("1989_tv", 0)),
    ("1989", "2", "Blank Space", ("1989_og", 1), ("1989_tv", 1)),
    ("1989", "3", "Style", ("1989_og", 2), ("1989_tv", 2)),
    ("1989", "4", "Out Of The Woods", ("1989_og", 3), ("1989_tv", 3)),
    ("1989", "5", "All You Had To Do Was Stay", ("1989_og", 4), ("1989_tv", 4)),
    ("1989", "6", "Shake It Off", ("1989_og", 5), ("1989_tv", 5)),
    ("1989", "7", "I Wish You Would", ("1989_og", 6), ("1989_tv", 6)),
    ("1989", "8", "Bad Blood", ("1989_og", 7), ("1989_tv", 7)),
    ("1989", "9", "Wildest Dreams", ("1989_og", 8), ("1989_tv", 8)),
    ("1989", "10", "How You Get The Girl", ("1989_og", 9), ("1989_tv", 9)),
    ("1989", "11", "This Love", ("1989_og", 10), ("1989_tv", 10)),
    ("1989", "12", "I Know Places", ("1989_og", 11), ("1989_tv", 11)),
    ("1989", "13", "Clean", ("1989_og", 12), ("1989_tv", 12)),
    ("1989", "14", "Wonderland", ("1989_og", 13), ("1989_tv", 13)),
    ("1989", "15", "You Are In Love", ("1989_og", 14), ("1989_tv", 14)),
    ("1989", "16", "New Romantics", ("1989_og", 15), ("1989_tv", 15)),
    ("1989", "17", "\"Slut!\" (From The Vault)", None, ("1989_tv", 16)),
    ("1989", "18", "Say Don't Go (From The Vault)", None, ("1989_tv", 17)),
    ("1989", "19", "Now That We Don't Talk (From The Vault)", None, ("1989_tv", 18)),
    ("1989", "20", "Suburban Legends (From The Vault)", None, ("1989_tv", 19)),
    ("1989", "21", "Is It Over Now? (From The Vault)", None, ("1989_tv", 20)),
    ("1989", "22", "Bad Blood (feat. Kendrick Lamar)", ("bad_blood_og", 0), ("1989_tv", 21)),

    # 3. reputation (15 tracks)
    ("reputation", "1", "...Ready For It?", ("reputation", 0), None),
    ("reputation", "2", "End Game (feat. Ed Sheeran, Future)", ("reputation", 1), None),
    ("reputation", "3", "I Did Something Bad", ("reputation", 2), None),
    ("reputation", "4", "Don’t Blame Me", ("reputation", 3), None),
    ("reputation", "5", "Delicate", ("reputation", 4), None),
    ("reputation", "6", "Look What You Made Me Do", ("reputation", 5), None),
    ("reputation", "7", "So It Goes...", ("reputation", 6), None),
    ("reputation", "8", "Gorgeous", ("reputation", 7), None),
    ("reputation", "9", "Getaway Car", ("reputation", 8), None),
    ("reputation", "10", "King Of My Heart", ("reputation", 9), None),
    ("reputation", "11", "Dancing With Our Hands Tied", ("reputation", 10), None),
    ("reputation", "12", "Dress", ("reputation", 11), None),
    ("reputation", "13", "This Is Why We Can’t Have Nice Things", ("reputation", 12), None),
    ("reputation", "14", "Call It What You Want", ("reputation", 13), None),
    ("reputation", "15", "New Year’s Day", ("reputation", 14), None),

    # 4. Lover (20 tracks)
    ("Lover", "1", "I Forgot That You Existed", ("lover", 0), None),
    ("Lover", "2", "Cruel Summer", ("lover", 1), None),
    ("Lover", "3", "Lover", ("lover", 2), None),
    ("Lover", "4", "The Man", ("lover", 3), None),
    ("Lover", "5", "The Archer", ("lover", 4), None),
    ("Lover", "6", "I Think He Knows", ("lover", 5), None),
    ("Lover", "7", "Miss Americana & The Heartbreak Prince", ("lover", 6), None),
    ("Lover", "8", "Paper Rings", ("lover", 7), None),
    ("Lover", "9", "Cornelia Street", ("lover", 8), None),
    ("Lover", "10", "Death By A Thousand Cuts", ("lover", 9), None),
    ("Lover", "11", "London Boy", ("lover", 10), None),
    ("Lover", "12", "Soon You’ll Get Better (feat. The Chicks)", ("lover", 11), None),
    ("Lover", "13", "False God", ("lover", 12), None),
    ("Lover", "14", "You Need To Calm Down", ("lover", 13), None),
    ("Lover", "15", "Afterglow", ("lover", 14), None),
    ("Lover", "16", "ME! (feat. Brendon Urie of Panic! At The Disco)", ("lover", 15), None),
    ("Lover", "17", "It’s Nice To Have A Friend", ("lover", 16), None),
    ("Lover", "18", "Daylight", ("lover", 17), None),
    ("Lover", "—", "All Of The Girls You Loved Before", ("aotgylb", 0), None),
    ("Lover", "—", "Lover (Remix) [feat. Shawn Mendes]", ("lover_remix", 0), None),

    # 5. folklore (deluxe version - 17 studio tracks)
    ("folklore", "1", "the 1", ("folklore", 0), None),
    ("folklore", "2", "cardigan", ("folklore", 1), None),
    ("folklore", "3", "the last great american dynasty", ("folklore", 2), None),
    ("folklore", "4", "exile (feat. Bon Iver)", ("folklore", 3), None),
    ("folklore", "5", "my tears ricochet", ("folklore", 4), None),
    ("folklore", "6", "mirrorball", ("folklore", 5), None),
    ("folklore", "7", "seven", ("folklore", 6), None),
    ("folklore", "8", "august", ("folklore", 7), None),
    ("folklore", "9", "this is me trying", ("folklore", 8), None),
    ("folklore", "10", "illicit affairs", ("folklore", 9), None),
    ("folklore", "11", "invisible string", ("folklore", 10), None),
    ("folklore", "12", "mad woman", ("folklore", 11), None),
    ("folklore", "13", "epiphany", ("folklore", 12), None),
    ("folklore", "14", "betty", ("folklore", 13), None),
    ("folklore", "15", "peace", ("folklore", 14), None),
    ("folklore", "16", "hoax", ("folklore", 15), None),
    ("folklore", "17", "the lakes", ("folklore", 16), None),

    # 6. evermore (deluxe version - 17 tracks)
    ("evermore", "1", "willow", ("evermore", 0), None),
    ("evermore", "2", "champagne problems", ("evermore", 1), None),
    ("evermore", "3", "gold rush", ("evermore", 2), None),
    ("evermore", "4", "‘tis the damn season", ("evermore", 3), None),
    ("evermore", "5", "tolerate it", ("evermore", 4), None),
    ("evermore", "6", "no body, no crime (feat. HAIM)", ("evermore", 5), None),
    ("evermore", "7", "happiness", ("evermore", 6), None),
    ("evermore", "8", "dorothea", ("evermore", 7), None),
    ("evermore", "9", "coney island (feat. The National)", ("evermore", 8), None),
    ("evermore", "10", "ivy", ("evermore", 9), None),
    ("evermore", "11", "cowboy like me", ("evermore", 10), None),
    ("evermore", "12", "long story short", ("evermore", 11), None),
    ("evermore", "13", "marjorie", ("evermore", 12), None),
    ("evermore", "14", "closure", ("evermore", 13), None),
    ("evermore", "15", "evermore (feat. Bon Iver)", ("evermore", 14), None),
    ("evermore", "16", "right where you left me", ("evermore", 15), None),
    ("evermore", "17", "it’s time to go", ("evermore", 16), None),

    # 7. Midnights (The Til Dawn Edition - 23 tracks + You're Losing Me)
    ("Midnights", "1", "Lavender Haze", ("midnights", 0), None),
    ("Midnights", "2", "Maroon", ("midnights", 1), None),
    ("Midnights", "3", "Anti-Hero", ("midnights", 2), None),
    ("Midnights", "4", "Snow On The Beach (feat. Lana Del Rey)", ("midnights", 3), None),
    ("Midnights", "5", "You’re On Your Own, Kid", ("midnights", 4), None),
    ("Midnights", "6", "Midnight Rain", ("midnights", 5), None),
    ("Midnights", "7", "Question...?", ("midnights", 6), None),
    ("Midnights", "8", "Vigilante Shit", ("midnights", 7), None),
    ("Midnights", "9", "Bejeweled", ("midnights", 8), None),
    ("Midnights", "10", "Labyrinth", ("midnights", 9), None),
    ("Midnights", "11", "Karma", ("midnights", 10), None),
    ("Midnights", "12", "Sweet Nothing", ("midnights", 11), None),
    ("Midnights", "13", "Mastermind", ("midnights", 12), None),
    ("Midnights", "14", "The Great War", ("midnights", 13), None),
    ("Midnights", "15", "Bigger Than The Whole Sky", ("midnights", 14), None),
    ("Midnights", "16", "Paris", ("midnights", 15), None),
    ("Midnights", "17", "High Infidelity", ("midnights", 16), None),
    ("Midnights", "18", "Glitch", ("midnights", 17), None),
    ("Midnights", "19", "Would’ve, Could’ve, Should’ve", ("midnights", 18), None),
    ("Midnights", "20", "Dear Reader", ("midnights", 19), None),
    ("Midnights", "21", "Hits Different", ("midnights", 20), None),
    ("Midnights", "22", "Snow On The Beach (feat. More Lana Del Rey)", ("midnights", 21), None),
    ("Midnights", "23", "Karma (feat. Ice Spice)", ("midnights", 22), None),
    ("Midnights", "—", "You’re Losing Me (From The Vault)", ("ylm", 0), None),

    # 8. TTPD: The Anthology (31 tracks)
    ("TTPD", "1", "Fortnight (feat. Post Malone)", ("ttpd", 0), None),
    ("TTPD", "2", "The Tortured Poets Department", ("ttpd", 1), None),
    ("TTPD", "3", "My Boy Only Breaks His Favorite Toys", ("ttpd", 2), None),
    ("TTPD", "4", "Down Bad", ("ttpd", 3), None),
    ("TTPD", "5", "So Long, London", ("ttpd", 4), None),
    ("TTPD", "6", "But Daddy I Love Him", ("ttpd", 5), None),
    ("TTPD", "7", "Fresh Out The Slammer", ("ttpd", 6), None),
    ("TTPD", "8", "Florida!!! (feat. Florence + The Machine)", ("ttpd", 7), None),
    ("TTPD", "9", "Guilty as Sin?", ("ttpd", 8), None),
    ("TTPD", "10", "Who’s Afraid of Little Old Me?", ("ttpd", 9), None),
    ("TTPD", "11", "I Can Fix Him (No Really I Can)", ("ttpd", 10), None),
    ("TTPD", "12", "loml", ("ttpd", 11), None),
    ("TTPD", "13", "I Can Do It With a Broken Heart", ("ttpd", 12), None),
    ("TTPD", "14", "The Smallest Man Who Ever Lived", ("ttpd", 13), None),
    ("TTPD", "15", "The Alchemy", ("ttpd", 14), None),
    ("TTPD", "16", "Clara Bow", ("ttpd", 15), None),
    ("TTPD", "17", "The Black Dog", ("ttpd", 16), None),
    ("TTPD", "18", "imgonnagetyouback", ("ttpd", 17), None),
    ("TTPD", "19", "The Albatross", ("ttpd", 18), None),
    ("TTPD", "20", "Chloe or Sam or Sophia or Marcus", ("ttpd", 19), None),
    ("TTPD", "21", "How Did It End?", ("ttpd", 20), None),
    ("TTPD", "22", "So High School", ("ttpd", 21), None),
    ("TTPD", "23", "I Hate It Here", ("ttpd", 22), None),
    ("TTPD", "24", "thanK you aIMee", ("ttpd", 23), None),
    ("TTPD", "25", "I Look in People’s Windows", ("ttpd", 24), None),
    ("TTPD", "26", "The Prophecy", ("ttpd", 25), None),
    ("TTPD", "27", "Cassandra", ("ttpd", 26), None),
    ("TTPD", "28", "Peter", ("ttpd", 27), None),
    ("TTPD", "29", "The Bolter", ("ttpd", 28), None),
    ("TTPD", "30", "Robin", ("ttpd", 29), None),
    ("TTPD", "31", "The Manuscript", ("ttpd", 30), None),

    # 9. TLOAS (16 tracks)
    ("TLOAS", "1", "The Fate of Ophelia", ("showgirl", 0), None),
    ("TLOAS", "2", "Elizabeth Taylor", ("showgirl", 1), None),
    ("TLOAS", "3", "Opalite", ("showgirl", 2), None),
    ("TLOAS", "4", "Father Figure", ("showgirl", 3), None),
    ("TLOAS", "5", "Eldest Daughter", ("showgirl", 4), None),
    ("TLOAS", "6", "Ruin The Friendship", ("showgirl", 5), None),
    ("TLOAS", "7", "Actually Romantic", ("showgirl", 6), None),
    ("TLOAS", "8", "Wi$h Li$t", ("showgirl", 7), None),
    ("TLOAS", "9", "Wood", ("showgirl", 8), None),
    ("TLOAS", "10", "CANCELLED!", ("showgirl", 9), None),
    ("TLOAS", "11", "Honey", ("showgirl", 10), None),
    ("TLOAS", "12", "The Life of a Showgirl (feat. Sabrina Carpenter)", ("showgirl", 11), None),
    ("TLOAS", "13", "Patient Zero", ("showgirl", 12), None),
    ("TLOAS", "14", "Cleveland!", ("showgirl", 13), None),
    ("TLOAS", "15", "Pink Clouding", ("showgirl", 14), None),
    ("TLOAS", "16", "Babylon", ("showgirl", 15), None),

        # Other (22 Standalone Singles & Features + 6 Holiday EP Tracks)
    ("Other", "—", "I Heart ?", ("fearless_jp", 19), None),
    ("Other", "—", "Beautiful Eyes", ("fearless_jp", 16), None),
    ("Other", "—", "Crazier", ("crazier", 0), None),
    ("Other", "—", "Two Is Better Than One (feat. Taylor Swift)", ("two_is_better", 0), None),
    ("Other", "—", "Both of Us (feat. Taylor Swift)", ("both_of_us", 0), None),
    ("Other", "—", "Highway Don't Care", ("highway_dont_care", 0), None),
    ("Other", "—", "Sweeter Than Fiction", ("sweeter_than_fiction", 0), None),
    ("Other", "—", "I Don’t Wanna Live Forever", ("idwlf", 0), None),
    ("Other", "—", "September - Recorded at The Tracking Room Nashville", ("september", 1), None),
    ("Other", "—", "Babe", ("babe", 0), None),
    ("Other", "—", "Beautiful Ghosts", ("beautiful_ghosts", 0), None),
    ("Other", "—", "Christmas Tree Farm", ("christmas_tree_farm", 0), None),
    ("Other", "—", "Macavity", ("macavity", 0), None),
    ("Other", "—", "Only The Young", ("only_the_young", 0), None),
    ("Other", "—", "Gasoline (feat. Taylor Swift)", ("gasoline", 0), None),
    ("Other", "—", "Renegade (feat. Taylor Swift)", ("renegade", 0), None),
    ("Other", "—", "Birch (feat. Taylor Swift)", ("birch", 0), None),
    ("Other", "—", "The Joker And The Queen (feat. Taylor Swift)", ("joker_queen", 0), None),
    ("Other", "—", "Carolina", ("carolina", 0), None),
    ("Other", "—", "The Alcott (feat. Taylor Swift)", ("the_alcott", 0), None),
    ("Other", "—", "us. (feat. Taylor Swift)", ("us", 0), None),
    ("Other", "—", "I Knew It, I Knew You", ("i_knew_it", 0), None),
    ("Other", "1", "Last Christmas", ("holiday_ep", 0), None),
    ("Other", "2", "Christmases When You Were Mine", ("holiday_ep", 1), None),
    ("Other", "3", "Santa Baby", ("holiday_ep", 2), None),
    ("Other", "4", "Silent Night", ("holiday_ep", 3), None),
    ("Other", "5", "Christmas Must Be Something More", ("holiday_ep", 4), None),
    ("Other", "6", "White Christmas", ("holiday_ep", 5), None),
]

# Excel Alts
EXCEL_ALTS = [
    ("Teardrops On My Guitar (Pop Version)", ("debut", 14)),
    ("Mine (POP Mix)", ("speak_now_dlx", 0)),
    ("The Story Of Us (US Version)", ("speak_now_dlx", 6)),
    ("Back To December (Acoustic)", ("speak_now_dlx", 17)),
    ("Haunted (Acoustic Version)", ("speak_now_dlx", 18)),
    ("Treacherous (Original Demo Recording)", ("red_og", 19)),
    ("Red (Original Demo Recording)", ("red_og", 20)),
    ("I Know Places (Voice Memo)", ("1989_og", 16)),
    ("I Wish You Would (Voice Memo)", ("1989_og", 17)),
    ("Blank Space (Voice Memo)", ("1989_og", 18)),
]

def scrape_counts(context, url, min_expected=1):
    payloads = []
    page = context.new_page()
    page.on("response", lambda r: payloads.append(r.text()) if ("pathfinder" in r.url or "spotify.com" in r.url) else None)
    page.goto(url, wait_until="domcontentloaded", timeout=60000)

    for _ in range(25):  # polls every 0.3s (up to 7.5s max) and exits immediately once counts arrive!
        for blob in payloads:
            m = re.findall(r'"playcount"\s*:\s*"?(\d+)"?', blob, flags=re.I)
            if len(m) >= min_expected:
                page.close()
                return [int(x) for x in m]
        page.wait_for_timeout(300)

    html, text = page.content(), page.inner_text("body")
    page.close()

    for blob in payloads + [html]:
        m = re.findall(r'"playcount"\s*:\s*"?(\d+)"?', blob, flags=re.I)
        if len(m) >= min_expected:
            return [int(x) for x in m]
    vis = re.findall(r'\b\d{1,3}(?:,\d{3}){2,3}\b', text)
    return [int(x.replace(",", "")) for x in vis] if len(vis) >= min_expected else []

def main():
    data = json.load(open(DATA_FILE, encoding="utf-8")) if os.path.exists(DATA_FILE) else {"dates": [], "history": {}}
    today = (datetime.now(WIB) - timedelta(hours=42)).strftime("%Y-%m-%d")

    prev_dates = [d for d in data["dates"] if d != today]
    base_date = sorted(prev_dates)[-1] if (today in data["history"] and prev_dates) else (sorted(data["dates"])[-1] if data["dates"] else None)
    base_tracks = data["history"][base_date]["tracks"] if base_date else []
    base_map = {(t.get("era", "evermore"), t["title"]): t for t in base_tracks}

    scraped = {}
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            viewport={"width": 1280, "height": 3200},
        )
        ctx.route("**/*", lambda route: route.abort() if route.request.resource_type in {"image", "media", "font"} else route.continue_())
        if sp_dc := os.environ.get("SPOTIFY_SP_DC", "").strip():
            ctx.add_cookies([{"name": "sp_dc", "value": sp_dc, "domain": ".spotify.com", "path": "/", "httpOnly": True, "secure": True}])
        for k, url in SOURCES.items():
            scraped[k] = scrape_counts(ctx, url, 1)
            print(f"{k}: {len(scraped[k])}")
        browser.close()

    tracks = []
    for era, num, title, og_ref, tv_ref in CATALOG:
        prev = base_map.get((era, title), {})
        get_val = lambda ref, fallback: scraped[ref[0]][ref[1]] if (ref and ref[1] < len(scraped.get(ref[0], []))) else fallback

        prev_og = prev.get("og_total", prev.get("total", 0))
        og_tot = get_val(og_ref, prev_og) if og_ref else None
        og_day = (og_tot - prev_og) if (og_ref and prev_og > 0 and og_tot >= prev_og) else (0 if og_ref else None)

        prev_tv = prev.get("tv_total", 0)
        tv_tot = get_val(tv_ref, prev_tv) if tv_ref else None
        tv_day = (tv_tot - prev_tv) if (tv_ref and prev_tv > 0 and tv_tot >= prev_tv) else (0 if tv_ref else None)

        row = {"era": era, "num": num, "title": title, "total": (og_tot or 0) + (tv_tot or 0), "daily": (og_day or 0) + (tv_day or 0)}
        if tv_ref:
            row.update({"tv_total": tv_tot, "tv_daily": tv_day})
            if og_ref:
                row.update({"og_total": og_tot, "og_daily": og_day})
        tracks.append(row)

    # Excel Alts
    prev_alts = {t["title"]: t for t in data.get("excel_alts", {}).get("tracks", [])}
    excel_tracks = []
    for title, ref in EXCEL_ALTS:
        old_tot = prev_alts.get(title, {}).get("total", 0)
        new_tot = scraped[ref[0]][ref[1]] if (ref and ref[1] < len(scraped.get(ref[0], []))) else old_tot
        excel_tracks.append({
            "title": title,
            "total": new_tot,
            "updated": new_tot > old_tot
        })

    new_sum = sum(t["total"] for t in tracks)
    latest_date = sorted(data["dates"])[-1] if data["dates"] else None
    latest_sum = sum(t["total"] for t in data["history"][latest_date]["tracks"]) if latest_date else 0

    if new_sum > 0 and (latest_date is None or new_sum > latest_sum):
        if today not in data["dates"]:
            data["dates"] = sorted(data["dates"] + [today], reverse=True)
        data["history"][today] = {"updated_at": datetime.now(timezone.utc).strftime("%d %b %Y, %H:%M UTC"), "tracks": tracks}
        # Excel Alts
        data["excel_alts"] = {
            "updated_at": datetime.now(timezone.utc).strftime("%d %b %Y, %H:%M UTC"),
            "tracks": excel_tracks
        }
        
        json.dump(data, open(DATA_FILE, "w", encoding="utf-8"), indent=2)
        
    # Excel Alts
    elif excel_tracks and not data.get("excel_alts"):
        data["excel_alts"] = {
            "updated_at": datetime.now(timezone.utc).strftime("%d %b %Y, %H:%M UTC"),
            "tracks": excel_tracks
        }
        json.dump(data, open(DATA_FILE, "w", encoding="utf-8"), indent=2)

if __name__ == "__main__":
    main()
