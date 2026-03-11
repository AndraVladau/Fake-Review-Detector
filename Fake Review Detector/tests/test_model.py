import pandas as pd
from scipy.sparse import csr_matrix, hstack
import json
import joblib
from textblob import TextBlob
import string
from nltk.corpus import stopwords

def preprocess_text(text):
    if pd.isna(text):
        return ""
    
    text = text.lower()
    text = text.translate(str.maketrans('', '', string.punctuation))
    
    stop_words = set(stopwords.words('english'))
    tokens = text.split()
    filtered_tokens = [word for word in tokens if word not in stop_words]
    
    return ' '.join(filtered_tokens)

def handcraft_features(text):
    features = {}
    if not text:
        features['char_count'] = 0
        features['word_count'] = 0
        features['polarity'] = 0
        features['subjectivity'] = 0
    else:
        tb = TextBlob(text)
        features['char_count'] = len(text)
        features['word_count'] = len(text.split())
        features['polarity'] = tb.sentiment.polarity
        features['subjectivity'] = tb.sentiment.subjectivity
    return features

def testing(model, tf_idf_vectorizer, scaler):
    test_list = [
        "I know this was just a novella, but it did the enemies to lovers trope a lot better than certain books/series. The only 'flaw' is that the transition period from enemies to lovers, or technically enemies to comfortable-together to lovers, could've used a few more scenes in between. For example, a lot of the book is Wicked being determined to use her as bait, locking her up in the cage and so on, and then one day he's smiling and blushing and it feels a bit too fast. But otherwise it was perfect. The romance and steamy scenes and cooking together and yes. Yes. Brilliant. I'm excited for To Wake a Kingdom now, I hope it's set in the same world and we get a cameo from these characters.",
        "Oh, what a delight it was to receive a product that barely resembles its description! Truly, the craftsmanship of disappointment is an underrated art. Five stars for creative interpretation.",
        "okay. wow. this is soooo much better than i thought it would be. definitely a case of “dont judge a book by its cover” because the cheesy budget 2000s YA-esque cover doesnt even hint at how exciting this story is.",
        "Upon reception of the aforementioned item, I proceeded to evaluate its operational integrity, during which I observed a marginal yet consistent discrepancy in performance metrics compared to stated specifications.",
        "I can't even describe how amazing this product is!!! Like, wow, it saved my life and I tell EVERYONE about it! Best thing EVER created!!!!!!!",
        "I don’t usually rate/review books I don’t finish but this is genuinely the worst book I’ve ever read - which I don’t say lightly. Usually I’ll never say outright “don’t read this book” but my god. I have never been so baffled as to how this has so many high ratings. This book is clearly just here for the aesthetics, an angsty romance on a “dark academia” backdrop - or an attempt at one. The first few pages initially impressed me for its pretty gothic designs, a playlist, map, the full shebang. But lo and behold, it seems more energy was put into the design of the book that it’s contents, for it was riddled with errors and clearly needed an editor. Being self published I could let the occasional typo slide, but when the fourth one I came across was a misspelling of the word “happy” on a page with a whole seven words in total on it, in a huge graphic design quote…that just made me think the author hadn’t even bothered to read it through either. So why should I? Not only that, but the dark academia aesthetic it was apparently striving for was nowhere to be seen beyond needing a reason for all these characters to be in one building. The dialogue made me cringe so hard I physically recoiled, and what I assume was meant to be a steamy sex scene just read like a violation. So yeah, a DNF from me.",
        "The synergistic interaction of its modular components delivered a surprisingly seamless user experience, exceeding baseline expectations across multiple operational domains.",
        "This was a little bit of a mess. It wasn't all bad but it definitely could've been better. Quicksilver technically has the puzzle pieces for a fantasy romance but they feel randomly thrown together. Some things work, other things doesn’t. As a whole it was just jumbled, confusing and spectacularly ordinary.  Whilst I see the potential for this book, I feel incredibly frustrated at how it was executed. It's like someone tried to analyse what made other romantasies a success but have no idea on how to actually accomplish that. For example, I recognise that they tried hard to create that badass, sassy, strong fmc in Saeris - which normally is my favourite type of fmc. The end result ended up simply being just that; try-hard. Her comebacks constantly felt weak, forced and ultimately became quite cringe. I don't think I've ever been more unintrigued by a fmc in a long time. The love interest, Kingfisher(I know, the name is absolutely atrocious) was at least a tiny bit more interesting. It's unfortunate the only perspective we got in the book was by the least fascinating character. Over to the romance. This author has not heard of slow burn or building tension. They never had enough chemistry for their heated moments, it was always so sudden without any sort of build up. Their 'banter' was him smelling how aroused she was around him and him being overly cocky about that. I prefer my fictional men well and truly obsessed, please and thank you - but as we never got his perspective we didn't really get to see that, now did we. I did enjoy some scenes between them, especially in the second half. However, exactly everything felt too rushed when it came to their romance and I think you just have to accept that if you want to enjoy this. Over to the writing. It consisted of run-on sentences, an overuse of the word 'fuck'*, long-ass chapters and plot holes on top of plot holes. One of my favourite thing about reading a fantasy romance is the world building and the magic systems. For me that is where the story truly comes alive. In this book that was an afterthought and doesn't seem particularly thought through. We get no explanation on how their magic works or what powers they have. Based on reading this, it seems as if there are absolutely no limitations to it, which is such a lazy move on the author's part. The writer constantly chose convenience over clarity or logic, and it angered me every time. Trying to end this on a somewhat positive note, this definitely gave me those fae fantasy vibes I've been longing for. I do think the overall story is interesting enough, even if it's incredibly overhyped in my opinion. For me this book was carried by the side characters; Onyx, Wendy, Carrion, Lorreth & Ren. All my love goes to them. I'd be fine if they kill off Saeris in the next one tbh. *The word fuck(or versions, e.g. fucking) was used 387 times according to my kindle.",
        "While I appreciated the timely delivery and sleek design, the complete lack of functionality renders it utterly useless. Still, I might recommend it—if aesthetics are all you care about",
        "BRACE YOURSELVES FRIENDS! WE ARE BACK IN THE LOG WORLD….with a twist. And OMG did this story consume me. It's intense and chaotic and full of fire and vitriol and PAIN. But it's so devastatingly beautiful and emotional. It’s dark (Niko-Bran fans should know this relationship dynamic is much darker) but it’s also got the most compelling wholesomeness to it also. It’s endearing…with EPIC TEETH. I just was ADDICTED to their dynamic, to both of these characters, to their toxic chaos. I just love them SO SO much. And it WRECKED ME in every way. I wanted to throw things, I cried, and I was wonderfully consumed by every word. I spent half the time freaking out, and the rest being eaten whole by all of them. I don’t want to say too much, because this one is full of so many surprises, twists and turns. But from their first meeting, these two are straight cataclysmic explosive fire. There are SO many layers to their dynamic, even from the start. Their chemistry is compelling and chaotic and toxic and sweet and endearing and violent and gentle all at once LOL. But they do truly feel like SOUL MATES. TRULY. They complete each other, improve each other, make it safe for the other, and accept each other. Their love is somehow completely toxic but healing to them both.The psychology and power dynamics are FASCINATING! Golden boy Gareth is REVELATION- I never anticipated after reading LOG I would be as obsessed with him as I am, but truly I love him as one of my top Rina men. He’s nothing like what I expected, and Kayden sees him better than everyone- and I love that he sees the worst in Kayden and loves him for it. And Kayden- HOLY SMOKES. Holy alpha psycho energy. He’s like a hurricane of dominant energy- and we’re all merciless to his pull. Again, this story is every bit as beautiful as it is toxic. I cried, multiple times. Their story is so INTENSE- truly emotionally chaotic. And I felt it so deeply- the anger, the sadness, the hurt, the confusion. But most of all, the pain. There are a lot of twists and turns, secrets and hurdles….but I loved most of all that at the core this is a story of two men finding themselves in each other. Two strong, menacing men quieting each other’s chaos…bringing each other to their knees, finding vulnerability and safety in the place they least expect. Which ultimately frees them - not only frees them the worlds that bind them, but also frees their ultimate selves. AND I COULD NOT LOVE THEM MORE. The audio is FAN FREAKING TASTIC. A large cast (because we have a few cameos), beautiful duet style narration, and the two main narrators of Kayden and Gareth bring SO MUCH emotion and energy to the performances. I was swept away in the powerful words and the brilliant vocal interpretation. Chef's kiss for the audio.",
        "This product has been designed to offer superior performance and reliability, exceeding all user expectations through advanced technological implementation. Its innovative features provide unparalleled efficiency and optimal user satisfaction.",
        "The item was delivered promptly and meets the quality standards outlined in the product description. We guarantee full customer satisfaction with this purchase due to its exceptional attributes and durability.",
        "Our comprehensive analysis reveals that this service operates at an optimal level, ensuring maximal output and minimal downtime. Clients have expressed consistent approval of its outstanding functionality and robustness.",
        "Experience the pinnacle of innovation with this state-of-the-art device, engineered to streamline daily tasks and enhance productivity through cutting-edge design and user-friendly interfaces.",
        "This product represents a significant advancement in its category, integrating multiple functionalities into a single platform to deliver seamless and efficient solutions for diverse applications."
    ]
    
    tfidf_features = tf_idf_vectorizer.transform(test_list)
    
    handcrafted_df = pd.DataFrame([handcraft_features(text) for text in test_list])
    handcrafted_scaled = scaler.transform(handcrafted_df)

    final_features = hstack([
        tfidf_features,
        csr_matrix(handcrafted_scaled)
    ])

    predicted_labels = model.predict(final_features)
    probabilities = model.predict_proba(final_features)

    results = []
    for i, item in enumerate(test_list):
        confidence = round(probabilities[i, predicted_labels[i]] * 100)

        label = "Computer" if predicted_labels[i] == 1 else "Human"

        results.append({
            "Review": i,
            "predictedLabel": label,
            "confidence": confidence
        })
    print(json.dumps(results), flush=True)

def test_main():
    model = joblib.load("C:/Users/aivla/Desktop/Andra/College/Licenta/Fake-Review-Detector/model/fake_review_model.joblib")
    tf_idf_vectorizer = joblib.load("C:/Users/aivla/Desktop/Andra/College/Licenta/Fake-Review-Detector/model/tf_idf_vectorizer.joblib")
    scaler = joblib.load("C:/Users/aivla/Desktop/Andra/College/Licenta/Fake-Review-Detector/model/scaler.joblib")
    testing(model, tf_idf_vectorizer, scaler)

test_main()
